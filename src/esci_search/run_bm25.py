"""Tune BM25 on dev, or write ranking files (protocols A and B) from a chosen setting."""

import argparse
import itertools
import time

import numpy as np
import pandas as pd
from ranking_eval import per_query_metrics

from .bm25 import BM25, tokenize, top_k
from .data import judged_rows, load_catalogue, load_split, to_run
from .paths import REPO, RUNS, WORK
from .provenance import stamp
from .text import product_texts

GRID = list(itertools.product([0.3, 0.6, 0.9, 1.2, 1.5, 2.0], [0.2, 0.4, 0.6, 0.75]))
# The first grid was best in its corner (k1 = 0.3, b = 0.75), so it was extended past it.
GRID_2 = list(itertools.product([0.05, 0.1, 0.2, 0.3, 0.45, 0.6], [0.75, 0.85, 0.95, 1.0]))


def rank(index: BM25, queries: pd.DataFrame, qrels: pd.DataFrame, ids: pd.Series, depth: int):
    pools = judged_rows(qrels, ids)
    rows_b, scores_b, scores_a = {}, {}, {}
    for q, text in zip(queries["query_id"], queries["query"], strict=True):
        scores = index.scores(text)
        rows_b[q] = top_k(scores, depth)
        scores_b[q] = scores[rows_b[q]]
        scores_a[q] = scores[pools[q]]
    pools = {q: pools[q] for q in rows_b}
    return to_run(pools, scores_a, ids), to_run(rows_b, scores_b, ids)


def random_runs(run_a: pd.DataFrame, run_b: pd.DataFrame, seed: int, depth: int = 50):
    """Protocol A: random order of the judged pool. Protocol B: random order of BM25's top 50."""
    rng = np.random.default_rng(seed)
    top = run_b.groupby("query_id", sort=False).head(depth).copy()
    return run_a.assign(score=rng.random(len(run_a))), top.assign(score=rng.random(len(top)))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["tune", "build", "run"])
    parser.add_argument("--fields", default="title_brand_bullets")
    parser.add_argument("--grid", type=int, choices=[1, 2], default=1)
    parser.add_argument("--k1", type=float, default=1.5)
    parser.add_argument("--b", type=float, default=0.75)
    parser.add_argument("--name", default="bm25_default")
    parser.add_argument("--split", default="dev")
    parser.add_argument("--depth", type=int, default=1000)
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--reason", default="")
    args = parser.parse_args()
    path = WORK / "indices" / args.name
    ids = load_catalogue(["product_id"])["product_id"]
    if args.mode in ("tune", "build"):
        start = time.time()
        tokenized = tokenize(product_texts(load_catalogue(), args.fields), ids=True)
        print(f"tokenized {args.fields} in {time.time() - start:.0f}s", flush=True)
    if args.mode == "build":
        BM25.build(tokenized, args.k1, args.b).save(path)
        return
    queries, qrels = load_split(args.split, args.final, args.reason)
    if args.mode == "run":
        run_a, run_b = rank(BM25.load(path), queries, qrels, ids, args.depth)
        out = RUNS / args.name
        out.mkdir(parents=True, exist_ok=True)
        run_a.to_parquet(out / f"{args.split}.A.parquet")
        run_b.to_parquet(out / f"{args.split}.B.parquet")
        stamp(out)
        return
    if args.split != "dev":
        raise SystemExit("tuning is allowed on dev only")
    rows = []
    for k1, b in GRID if args.grid == 1 else GRID_2:
        start = time.time()
        index = BM25.build(tokenized, k1, b)
        run_a, run_b = rank(index, queries, qrels, ids, 200)
        for protocol, run in (("A", run_a), ("B", run_b)):
            scores = per_query_metrics(run, qrels, list(queries["query_id"]), protocol)
            means = {m: float(np.nanmean(v)) for m, v in scores.items()}
            rows.append({"fields": args.fields, "k1": k1, "b": b, "protocol": protocol, **means})
        print(rows[-1], f"{time.time() - start:.0f}s", flush=True)
        pd.DataFrame(rows).to_csv(
            REPO / "results" / f"bm25_tuning_{args.fields}_grid{args.grid}.csv", index=False
        )


if __name__ == "__main__":
    main()
