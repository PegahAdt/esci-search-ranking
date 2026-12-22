"""Where does served first-stage quality go? Query encoder precision x index type, on dev."""

import argparse
import time

import faiss
import numpy as np
import pandas as pd
from ranking_eval import Store, compare, git_commit, per_query_metrics
from tokenizers import Tokenizer

from .compose import fuse
from .data import load_catalogue, load_split
from .engine import QUERY_PREFIX, session
from .paths import RESULTS, RUNS, WORK


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="bi-encoder run, export and index name")
    parser.add_argument("--index", action="append", help="names in indices/; default: --name")
    parser.add_argument("--ef", type=int, action="append", help="default: 800")
    args = parser.parse_args()
    faiss.omp_set_num_threads(8)
    queries, qrels = load_split("dev")
    ids = list(queries["query_id"])
    products = load_catalogue(["product_id"])["product_id"].to_numpy()
    position = pd.Series(np.arange(len(products)), index=products)
    onnx = WORK / "onnx" / args.name
    tokenizer = Tokenizer.from_file(str(onnx / "tokenizer.json"))
    tokenizer.no_padding()
    tokenizer.enable_truncation(64)
    facts: dict[str, tuple[float, str, str]] = {}

    def encode(file: str) -> np.ndarray:
        model, out = session(onnx / file, 1), []
        start = time.process_time()
        for text in queries["query"]:
            row = np.array([tokenizer.encode(QUERY_PREFIX + text).ids])
            feed = {"input_ids": row, "attention_mask": np.ones_like(row)}
            out.append(model.run(None, feed | {"token_type_ids": np.zeros_like(row)})[0][0])
        ms = (time.process_time() - start) * 1000 / len(out)
        facts[f"{file} encode"] = ms, "cpu_ms", "per query, 1 thread"
        return np.stack(out).astype(np.float32)

    vectors = {
        "PyTorch": np.load(RUNS / args.name / "dev.queries.npy").astype(np.float32),
        "ONNX fp32": encode("model.fp32.onnx"),
        "ONNX INT8": encode("model.int8.onnx"),
    }
    docs = np.load(RUNS / args.name / "catalogue.npy").astype(np.float32)
    exact = faiss.IndexFlatIP(docs.shape[1])
    exact.add(docs)
    del docs
    indexes = {"exact": exact}
    for file in args.index or [args.name]:
        for ef in args.ef or [800]:
            index = faiss.read_index(str(WORK / "indices" / f"{file}.faiss"), faiss.IO_FLAG_MMAP)
            index.hnsw.efSearch = ef
            indexes[f"{file} ef={ef}"] = index
    bm25 = pd.read_parquet(RUNS / "bm25_tuned" / "dev.B.parquet")
    reference = None
    for index_name, index in indexes.items():
        for encoder, q in vectors.items():
            scores, rows = index.search(q, 200)
            dense = pd.DataFrame(
                {
                    "query_id": np.repeat(ids, 200),
                    "product_id": products[rows.ravel()],
                    "score": scores.ravel().astype(float),
                }
            )
            fused = fuse(bm25, dense, position, [1.0, 2.0], 20.0, 200)
            for view, run in (("dense", dense), ("fused", fused)):
                values = per_query_metrics(run, qrels, ids, "B")["ndcg@10"]
                if reference is None:
                    reference = {}
                reference.setdefault(view, values)
                loss = compare(values, reference[view])
                note = f"dev, B nDCG@10; loss to PyTorch and exact {loss.delta:+.4f} [{loss.lo:+.4f}, {loss.hi:+.4f}]"
                facts[f"{encoder}, {index_name}, {view}"] = float(values.mean()), "ndcg", note
                print(encoder, index_name, view, round(float(values.mean()), 4), note, flush=True)
    print({k: round(v[0], 2) for k, v in facts.items() if v[1] == "cpu_ms"})
    Store(RESULTS).add_facts(f"serving_loss/{args.name}", facts, git_commit(), replace_topic=True)


if __name__ == "__main__":
    main()
