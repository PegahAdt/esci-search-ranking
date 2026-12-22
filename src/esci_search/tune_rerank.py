"""Grid over rerank depth and the weight of the first-stage order, on dev, Protocol B.

The same grid is used for the baseline (system 3) and for our own rerankers.
"""

import argparse
from multiprocessing import Pool

import numpy as np
import pandas as pd
from ranking_eval import per_query_metrics

from .compose import rerank
from .data import load_catalogue, load_split
from .paths import REPO, RUNS

DEPTHS, WEIGHTS, K = (10, 25, 50, 100), (0.0, 0.25, 0.5, 1.0, 2.0, 4.0), 20.0
SHOWN = ["ndcg@10", "ndcg@10_condensed", "unjudged@10", "irrelevant@5", "exact@1"]


def start(first: str, scores: str) -> None:
    global data
    ids = load_catalogue(["product_id"])["product_id"]
    position = pd.Series(np.arange(len(ids)), index=ids)
    lists = (pd.read_parquet(RUNS / r / "dev.B.parquet") for r in (first, scores))
    data = (*lists, position, *load_split("dev"))


def one(setting: tuple[int, float]) -> dict:
    first, scores, position, queries, qrels = data
    run = rerank(first, scores, position, setting[0], 200, setting[1], K)
    values = per_query_metrics(run, qrels, list(queries["query_id"]), "B")
    row = {"depth": setting[0], "first_weight": setting[1]}
    return row | {m: float(np.nanmean(values[m])) for m in SHOWN}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first", required=True)
    parser.add_argument("--scores", required=True)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    grid = [(d, w) for d in DEPTHS for w in WEIGHTS]
    with Pool(args.workers, start, (args.first, args.scores)) as pool:
        out = pd.DataFrame(pool.map(one, grid, chunksize=1))
    out = out.sort_values("ndcg@10", ascending=False)
    out.to_csv(REPO / "results" / f"rerank_tuning_{args.scores}.csv", index=False)
    print(args.scores)
    print(out.round(4).to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
