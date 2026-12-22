"""Slice columns for each query. Cut points come from train, so dev and test cannot move them."""

import argparse
import json
from collections import Counter

import numpy as np
import pandas as pd

from .data import load_catalogue, load_split
from .paths import DATA, REPO
from .text import product_texts, tokens

MAX_BRAND_TOKENS = 4


def ngrams(words: list[str], longest: int) -> set[str]:
    return {
        " ".join(words[i : i + n]) for n in range(1, longest + 1) for i in range(len(words) - n + 1)
    }


def catalogue_statistics(catalogue: pd.DataFrame, wanted: set[str]) -> dict:
    """Document frequency of query tokens, and which phrases behave like brands.

    A phrase counts as a brand if at least 5 products carry it as product_brand and at least
    half of the products with that phrase in the title are of that brand. The second condition
    removes brands that are also ordinary words.
    """
    df: Counter[str] = Counter()
    for text in product_texts(catalogue, "title_brand_bullets"):
        df.update(set(tokens(text)) & wanted)
    own = catalogue["brand"].fillna("").map(lambda b: " ".join(tokens(b)))
    brand_size = Counter(own)
    in_title: Counter[str] = Counter()
    matches: Counter[str] = Counter()
    for title, brand in zip(catalogue["title"].fillna(""), own, strict=True):
        found = ngrams(tokens(title), MAX_BRAND_TOKENS) & wanted
        in_title.update(p for p in found if brand_size.get(p, 0) >= 5)
        if brand in found:
            matches[brand] += 1
    brands = sorted(b for b, n in in_title.items() if b and matches[b] / n >= 0.5)
    return {"n_docs": len(catalogue), "df": dict(df), "brands": brands}


def rarest_idf(query: str, stats: dict) -> float:
    n = stats["n_docs"]
    found = [np.log((n + 1) / (stats["df"].get(t, 0) + 1)) for t in tokens(query)]
    return float(max(found, default=0.0))


def label(queries: pd.DataFrame, stats: dict, cuts: dict[str, list[float]] | None):
    length = queries["query"].map(lambda q: len(q.split()))
    idf = queries["query"].map(lambda q: rarest_idf(q, stats))
    if cuts is None:
        cuts = {"idf": np.quantile(idf, [1 / 3, 2 / 3]).tolist()}
    brands = set(stats["brands"])

    def tercile(values: pd.Series, edges: list[float], names: list[str]) -> np.ndarray:
        return np.asarray(names)[np.searchsorted(edges, values, side="left")]

    out = queries.copy()
    out["slice_length"] = np.select([length <= 2, length <= 4], ["1-2", "3-4"], "5+")
    out["slice_rarity"] = tercile(idf, cuts["idf"], ["common", "middle", "rare"])
    has_brand = queries["query"].map(lambda q: bool(ngrams(tokens(q), MAX_BRAND_TOKENS) & brands))
    out["slice_brand"] = np.where(has_brand, "brand", "generic")
    # Terciles do not exist here: 73% of train queries have exactly 16 judgments (decision D08).
    out["slice_density"] = tercile(queries["n_judged"], [16, 39], ["<=16", "17-39", "40+"])
    out["slice_source"] = queries["source"]
    return out, cuts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", action="append", required=True)
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--reason", default="")
    args = parser.parse_args()
    catalogue = load_catalogue(["product_id", "title", "brand", "bullet_point"])
    train, _ = load_split("train")
    frames = {s: load_split(s, args.final, args.reason)[0] for s in args.split}
    wanted: set[str] = set()
    for frame in [train, *frames.values()]:
        for query in frame["query"]:
            wanted |= ngrams(tokens(query), MAX_BRAND_TOKENS)
    stats = catalogue_statistics(catalogue, wanted)
    _, cuts = label(train, stats, None)
    (REPO / "results" / "slice_cuts.json").write_text(json.dumps(cuts, indent=1))
    for split, frame in frames.items():
        out, _ = label(frame, stats, cuts)
        out.to_parquet(DATA / f"{split}_slices.parquet")
        for column in [c for c in out if c.startswith("slice_")]:
            print(split, out[column].value_counts().to_dict())


if __name__ == "__main__":
    main()
