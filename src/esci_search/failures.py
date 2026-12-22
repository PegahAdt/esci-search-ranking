"""Show failing dev queries of the served system, stage by stage, for the error analysis.

A failure is a query that has an Exact product but nDCG@10 (Protocol B) in the lowest fifth. For
each one: where the best labelled Exact product stands in the BM25 list, the dense list, the fused
list and the final order, and what the system showed instead.
"""

import argparse

import numpy as np
import pandas as pd
from ranking_eval import per_query_metrics

from .data import load_catalogue, load_split
from .paths import RESULTS, RUNS


def ranks(run: pd.DataFrame) -> pd.Series:
    run = run.sort_values(["query_id", "score", "product_id"], ascending=[True, False, True])
    run = run.assign(rank=run.groupby("query_id").cumcount() + 1)
    return run.set_index(["query_id", "product_id"])["rank"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stages", nargs=4, required=True, help="runs: bm25 dense fused final")
    parser.add_argument("--count", type=int, default=30)
    args = parser.parse_args()
    queries, qrels = load_split("dev")
    runs = {
        stage: pd.read_parquet(RUNS / run / "dev.B.parquet")
        for stage, run in zip(("bm25", "dense", "fused", "final"), args.stages, strict=True)
    }
    values = per_query_metrics(runs["final"], qrels, list(queries["query_id"]), "B")["ndcg@10"]
    frame = queries.assign(ndcg=values)
    exact = qrels[qrels["label"] == "E"]
    frame = frame[frame["query_id"].isin(exact["query_id"])]
    worst = frame[frame["ndcg"] <= frame["ndcg"].quantile(0.2)]
    chosen = worst.sample(args.count, random_state=0).sort_values("query_id")
    place = {stage: ranks(run) for stage, run in runs.items()}
    titles = load_catalogue(["product_id", "title"]).set_index("product_id")["title"]
    label = qrels.set_index(["query_id", "product_id"])["label"]
    rows = []
    for q in chosen.itertuples():
        wanted = list(exact.loc[exact["query_id"] == q.query_id, "product_id"])
        best = {
            stage: min((rank.get((q.query_id, p), np.inf) for p in wanted), default=np.inf)
            for stage, rank in place.items()
        }
        final = place["final"][q.query_id].sort_values().index[:3]
        rows.append(
            {"query_id": q.query_id, "query": q.query, "ndcg": round(q.ndcg, 3), "n_exact": len(wanted)}
            | {f"best_exact_in_{k}": v for k, v in best.items()}
            | {"an_exact_product": titles[wanted[0]][:90]}
            | {
                f"shown_{i + 1}": f"[{label.get((q.query_id, p), '-')}] {titles[p][:80]}"
                for i, p in enumerate(final)
            }
        )  # fmt: skip
    out = pd.DataFrame(rows)
    print("cut-off", worst["ndcg"].max(), "failing queries", len(worst), "of", len(frame))
    out.to_csv(RESULTS.parent / "failures_dev.csv", index=False)
    for r in out.to_dict("records"):
        print(*r.values(), sep=" | ")


if __name__ == "__main__":
    main()
