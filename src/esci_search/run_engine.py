"""Run the served engine over a split and write ranking files for both protocols."""

import argparse
import multiprocessing as mp
import os

import pandas as pd

from .data import judged_rows, load_catalogue, load_split, to_run
from .engine import Engine
from .gate import FEATURES, features
from .paths import RUNS, WORK
from .provenance import stamp

_engine: Engine


def start(path: str, overrides: dict) -> None:
    global _engine
    import faiss

    faiss.omp_set_num_threads(1)
    _engine = Engine(WORK / "serving" / path, threads=1, **overrides)


def one(job: tuple) -> tuple:
    q, text, pool = job
    found = _engine.search(text)
    # In protocol A the gate's decision is the one the full pipeline makes for this query.
    reranked = found.reranked or _engine.gate is None
    return q, found, _engine.rank_pool(text, pool, reranked)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact")
    parser.add_argument("--name", required=True)
    parser.add_argument("--split", action="append", required=True)
    parser.add_argument("--system", help="override the system in serving.yaml")
    parser.add_argument("--rerank-depth", type=int)
    parser.add_argument("--first-weight", type=float, help="0 gives the plain reranker score")
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--reason", default="")
    args = parser.parse_args()
    given = {
        "system": args.system,
        "rerank_depth": args.rerank_depth,
        "first_weight": args.first_weight,
    }
    overrides = {k: v for k, v in given.items() if v is not None}
    ids = load_catalogue(["product_id"])["product_id"]
    out = RUNS / args.name
    out.mkdir(parents=True, exist_ok=True)
    workers = int(os.environ.get("SLURM_CPUS_PER_TASK", "2"))
    with mp.get_context("spawn").Pool(workers, start, (args.artifact, overrides)) as pool:
        for split in args.split:
            queries, qrels = load_split(split, args.final, args.reason)
            pools = judged_rows(qrels, ids)
            jobs = [
                (q, t, pools[q]) for q, t in zip(queries["query_id"], queries["query"], strict=True)
            ]
            done = pool.map(one, jobs, chunksize=8)
            to_run(
                {q: r.rows for q, r, _ in done}, {q: r.scores for q, r, _ in done}, ids
            ).to_parquet(out / f"{split}.B.parquet")
            to_run({q: pools[q] for q, _, _ in done}, {q: a for q, _, a in done}, ids).to_parquet(
                out / f"{split}.A.parquet"
            )
            info = []
            for (q, text, _), (_, r, _) in zip(jobs, done, strict=True):
                row = {
                    "query_id": q,
                    "reranked": r.reranked,
                    "gate_probability": r.gate_probability,
                }
                if len(r.first_stage[0]) == 2:
                    row |= dict(zip(FEATURES, features(text, *r.first_stage), strict=True))
                info.append(row)
            pd.DataFrame(info).to_parquet(out / f"{split}.info.parquet")
            stamp(out)
            print(args.name, split, len(done), "queries", flush=True)


if __name__ == "__main__":
    main()
