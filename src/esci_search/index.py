"""Build the served FAISS index (HNSW over quantised vectors) and compare it with exact search."""

import argparse
import os
import time

import faiss
import numpy as np
import pandas as pd
from ranking_eval import Store, git_commit

from .data import load_catalogue
from .paths import RESULTS, RUNS, WORK

QUANTIZERS = {"sq8": faiss.ScalarQuantizer.QT_8bit, "fp16": faiss.ScalarQuantizer.QT_fp16}


def build(
    docs: np.ndarray, m: int, ef_construction: int, quantizer: str = "sq8"
) -> faiss.IndexHNSWSQ:
    kind = QUANTIZERS[quantizer]
    index = faiss.IndexHNSWSQ(docs.shape[1], kind, m, faiss.METRIC_INNER_PRODUCT)
    index.hnsw.efConstruction = ef_construction
    sample = np.random.default_rng(0).choice(len(docs), min(100_000, len(docs)), replace=False)
    index.train(docs[np.sort(sample)].astype(np.float32))
    for start in range(0, len(docs), 50_000):
        index.add(docs[start : start + 50_000].astype(np.float32))
    return index


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="run directory with catalogue.npy")
    parser.add_argument("--m", type=int, default=32)
    parser.add_argument("--ef-construction", type=int, default=200)
    parser.add_argument("--quantizer", choices=list(QUANTIZERS), default="sq8")
    parser.add_argument("--tag", default="", help="suffix of the index name, to try variants")
    args = parser.parse_args()
    name = args.name + args.tag
    threads = int(os.environ.get("SLURM_CPUS_PER_TASK", "4"))
    faiss.omp_set_num_threads(threads)
    docs = np.load(RUNS / args.name / "catalogue.npy")
    path = WORK / "indices" / f"{name}.faiss"
    path.parent.mkdir(exist_ok=True)
    start = time.time()
    index = build(docs, args.m, args.ef_construction, args.quantizer)
    faiss.write_index(index, str(path))
    print(f"built in {time.time() - start:.0f}s, {path.stat().st_size / 1e9:.2f} GB", flush=True)

    ids = load_catalogue(["product_id"])["product_id"]
    position = pd.Series(np.arange(len(ids)), index=ids)
    queries = np.load(RUNS / args.name / "dev.queries.npy")
    exact = pd.read_parquet(RUNS / args.name / "dev.B.parquet")
    truth = position.loc[exact["product_id"]].to_numpy().reshape(len(queries), -1)
    facts: dict[str, tuple[float, str, str]] = {
        "disk_bytes": (path.stat().st_size, "bytes", path.name)
    }
    faiss.omp_set_num_threads(1)
    for ef in (400, 800, 1600):
        index.hnsw.efSearch = ef
        start = time.time()
        found = np.concatenate([index.search(q[None], 200)[1] for q in queries])
        ms = (time.time() - start) / len(queries) * 1000
        context = f"HNSW-{args.quantizer} M={args.m} efC={args.ef_construction} ef={ef}, all dev queries, 1 thread"
        for k in (10, 100, 200):
            pairs = zip(truth, found, strict=True)
            recall = np.mean([np.isin(t[:k], f[:k]).mean() for t, f in pairs])
            facts[f"recall@{k} ef={ef}"] = recall, "share", context
        facts[f"ms ef={ef}"] = ms, "ms", context
        print(ef, f"recall@200={recall:.4f} {ms:.2f} ms/query", flush=True)
    Store(RESULTS).add_facts(f"index/{name}", facts, git_commit(), replace_topic=True)


if __name__ == "__main__":
    main()
