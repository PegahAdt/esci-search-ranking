"""Run the checked-out code on the gate assets: write its rankings and its p95 latency.

This runs inside the code under test, so it computes no metric. gate_score.py turns the rankings
into metrics with the base branch's harness, and queries and labels come from the base's assets.

Rankings are split over processes, each with one thread, so they do not depend on the split.
Latency is measured afterwards in one process.
"""

import argparse
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import faiss
import numpy as np
import pandas as pd

from esci_search.engine import Engine


def load_engine(assets: Path) -> Engine:
    faiss.omp_set_num_threads(1)
    return Engine(assets, threads=1)


def ranking(query_id: str, ids: np.ndarray, rows: np.ndarray, scores: np.ndarray) -> pd.DataFrame:
    return pd.DataFrame({"query_id": query_id, "product_id": ids[rows], "score": scores})


def rank_part(assets: Path, questions: Path, part: int, parts: int) -> dict[str, pd.DataFrame]:
    engine = load_engine(assets)
    queries = pd.read_parquet(questions / "queries.parquet").iloc[part::parts]
    judged = pd.read_parquet(questions / "qrels.parquet", columns=["query_id", "product_id"])
    ids = np.array([i.decode() for i in engine.ids])
    judged["row"] = pd.Series(np.arange(len(ids)), index=ids).loc[judged["product_id"]].to_numpy()
    pools = {q: g.to_numpy() for q, g in judged.groupby("query_id")["row"]}
    out: dict[str, list[pd.DataFrame]] = {}
    for q, text in zip(queries["query_id"], queries["query"], strict=True):
        found = engine.search(text)
        # The served order is what counts, so the score here is the position, not the score.
        views = {"search": found.rows}
        views |= {name: rows[:200] for name, (rows, _) in found.first_stage[0].items()}
        for name, rows in views.items():
            out.setdefault(name, []).append(ranking(q, ids, rows, -np.arange(len(rows))))
        scores = engine.rank_pool(text, pools[q], engine.gate is None or found.reranked)
        out.setdefault("pool", []).append(ranking(q, ids, pools[q], scores))
    return {name: pd.concat(frames) for name, frames in out.items()}


def write_rankings(assets: Path, questions: Path, workers: int, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(workers) as pool:
        jobs = [pool.submit(rank_part, assets, questions, i, workers) for i in range(workers)]
        parts = [job.result() for job in jobs]
    for view in {name for part in parts for name in part}:
        pd.concat([p[view] for p in parts if view in p]).to_parquet(out / f"{view}.parquet")


def p95(assets: Path, questions: Path, count: int) -> float:
    engine = load_engine(assets)
    texts = list(pd.read_parquet(questions / "queries.parquet")["query"][:count])
    for text in texts[:20]:
        engine.search(text)
    times = []
    for text in texts:
        start = time.perf_counter()
        engine.search(text)
        times.append((time.perf_counter() - start) * 1000)
    return float(np.percentile(times, 95))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", type=Path, required=True)
    parser.add_argument("--questions", type=Path, required=True, help="assets of the base branch")
    parser.add_argument("--out", type=Path, required=True, help="JSON with the latency")
    parser.add_argument("--rankings", type=Path, help="directory for rankings; none: latency only")
    parser.add_argument("--latency-queries", type=int, default=200)
    parser.add_argument("--workers", type=int, default=len(os.sched_getaffinity(0)))
    args = parser.parse_args()
    if args.rankings:
        write_rankings(args.assets, args.questions, args.workers, args.rankings)
    out = {"p95_ms": p95(args.assets, args.questions, args.latency_queries)}
    args.out.write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
