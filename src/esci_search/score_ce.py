"""Score candidate lists (protocol B) and judged pools (protocol A) with a PyTorch cross-encoder.

Every candidate in the top `depth` is scored once. Shallower depths are then derived without
running the model again (see compose.py).
"""

import argparse

import pandas as pd

from . import nn
from .config import model_path
from .data import load_catalogue, load_split
from .paths import RUNS
from .provenance import stamp, text_settings
from .text import product_texts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", action="append", required=True)
    parser.add_argument("--candidates", required=True, help="run directory with <split>.B.parquet")
    parser.add_argument("--split", action="append", required=True)
    parser.add_argument("--fields", default="title_brand")
    parser.add_argument("--max-length", type=int, default=80)
    parser.add_argument("--depth", type=int, default=200)
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--reason", default="")
    args = parser.parse_args()
    catalogue = load_catalogue()
    for name in args.model:
        fields, max_length = text_settings(model_path(name), args.fields, args.max_length)
        texts = pd.Series(product_texts(catalogue, fields), index=catalogue["product_id"])
        model, tok = nn.load_cross(model_path(name)), nn.tokenizer(model_path(name))
        for split in args.split:
            queries, qrels = load_split(split, args.final, args.reason)
            text_of = queries.set_index("query_id")["query"]
            top = pd.read_parquet(RUNS / args.candidates / f"{split}.B.parquet")
            top = top.groupby("query_id", sort=False).head(args.depth)
            out = RUNS / f"ce_{name}__{args.candidates}"
            out.mkdir(parents=True, exist_ok=True)
            for protocol, frame in (("A", qrels), ("B", top)):
                frame = frame[["query_id", "product_id"]].reset_index(drop=True)
                q = text_of.loc[frame["query_id"]].tolist()
                p = texts.loc[frame["product_id"]].tolist()
                frame["score"] = nn.score_pairs(model, tok, q, p, max_length)
                frame.to_parquet(out / f"{split}.{protocol}.parquet")
            stamp(out)
            print(name, split, len(top), "pairs", flush=True)


if __name__ == "__main__":
    main()
