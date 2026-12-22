"""Grid over the fusion constant and the dense weight, on dev, Protocol B. All settings are kept."""

import argparse
import itertools

import numpy as np
import pandas as pd
from ranking_eval import per_query_metrics

from .compose import fuse
from .data import load_catalogue, load_split
from .paths import REPO, RUNS

GRID = list(itertools.product([5.0, 20.0, 60.0], [0.5, 1.0, 2.0, 4.0, 8.0]))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sparse", required=True)
    parser.add_argument("--dense", required=True)
    args = parser.parse_args()
    ids = load_catalogue(["product_id"])["product_id"]
    position = pd.Series(np.arange(len(ids)), index=ids)
    queries, qrels = load_split("dev")
    sparse, dense = (pd.read_parquet(RUNS / r / "dev.B.parquet") for r in (args.sparse, args.dense))
    rows = []
    for k, weight in GRID:
        run = fuse(sparse, dense, position, [1.0, weight], k, 200)
        scores = per_query_metrics(run, qrels, list(queries["query_id"]), "B")
        rows.append(
            {"k": k, "dense_weight": weight, **{m: float(np.nanmean(v)) for m, v in scores.items()}}
        )
    out = pd.DataFrame(rows).sort_values("ndcg@10", ascending=False)
    out.to_csv(REPO / "results" / f"fusion_tuning_{args.dense}.csv", index=False)
    print(
        out[
            [
                "k",
                "dense_weight",
                "ndcg@10",
                "ndcg@10_condensed",
                "recall@100",
                "recall@200",
                "unjudged@10",
            ]
        ]
        .round(4)
        .to_string()
    )


if __name__ == "__main__":
    main()
