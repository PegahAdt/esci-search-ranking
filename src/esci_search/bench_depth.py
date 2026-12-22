"""CPU time per query of each stage and rerank depth, one thread, one request at a time."""

import argparse
import json
import time
from pathlib import Path

import faiss
import numpy as np
from ranking_eval import Store, git_commit

from .data import load_split
from .engine import Engine
from .paths import RESULTS, WORK


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--depths", type=int, nargs="+", default=[5, 10, 15, 20, 25, 30, 40, 50, 100, 200]
    )
    parser.add_argument("--queries", type=int, default=300)
    args = parser.parse_args()
    faiss.omp_set_num_threads(1)
    engine = Engine(WORK / "serving" / args.artifact, system="fused_ce", threads=1)
    queries = load_split("dev")[0]["query"].sample(args.queries, random_state=1).tolist()
    for q in queries[:20]:
        engine.search(q)

    def cpu(function) -> float:
        start = time.process_time()
        function()
        return (time.process_time() - start) * 1000

    first, rerank = [], {d: [] for d in args.depths}
    for q in queries:
        engine.uses_ce = False
        first.append(cpu(lambda q=q: engine.search(q)))
        engine.uses_ce = True
        rows = engine.search(q).first_stage[1]
        for d in args.depths:
            rerank[d].append(cpu(lambda q=q, d=d, rows=rows: engine.rerank_scores(q, rows[:d])))
    out = {
        "first_stage_cpu_ms": float(np.mean(first)),
        "rerank_cpu_ms": {d: float(np.mean(v)) for d, v in rerank.items()},
    }
    args.out.write_text(json.dumps(out, indent=1))
    store, commit, topic = Store(RESULTS), git_commit(), f"cost/{args.artifact}"
    context = f"mean over {args.queries} dev queries, 1 thread, EPYC Turin"
    store.add_fact(topic, "first stage", out["first_stage_cpu_ms"], "cpu_ms", context, commit)
    for d, ms in out["rerank_cpu_ms"].items():
        store.add_fact(topic, f"rerank depth {d}", ms, "cpu_ms", context, commit)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
