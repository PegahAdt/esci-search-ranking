"""Build the small, complete serving directory used by the CI regression gate.

The full index does not fit a hosted runner. This one holds only the products judged for up to
2,000 fixed dev queries, with the same encoder, reranker, settings and code path.
"""

import argparse
import json
import shutil

import faiss
import numpy as np
import pandas as pd
import yaml

from .bm25 import BM25, tokenize
from .build_artifact import token_store, write_titles
from .data import load_catalogue, load_split
from .index import build
from .paths import REPO, RUNS, WORK
from .text import product_texts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact", required=True, help="full serving directory to shrink")
    parser.add_argument("--embeddings", required=True, help="run directory with catalogue.npy")
    parser.add_argument("--queries", type=int, default=2000)
    parser.add_argument("--system", help="override the system in serving.yaml")
    parser.add_argument("--out", default="gate_assets")
    args = parser.parse_args()
    full, out = WORK / "serving" / args.artifact, WORK / args.out
    shutil.rmtree(out, ignore_errors=True)
    queries, qrels = load_split("dev")
    queries = queries.sample(n=args.queries, random_state=0).sort_values("query_id")
    qrels = qrels[qrels["query_id"].isin(queries["query_id"])]
    catalogue = load_catalogue()
    keep = np.flatnonzero(catalogue["product_id"].isin(qrels["product_id"]))
    docs = np.load(RUNS / args.embeddings / "catalogue.npy", mmap_mode="r")[keep]
    catalogue = catalogue.iloc[keep].reset_index(drop=True)
    shutil.copytree(full / "encoder", out / "encoder")
    shutil.copytree(full / "reranker", out / "reranker")
    for name in ("serving.yaml", "gate.json", "manifest.json"):
        if (full / name).exists():
            shutil.copy(full / name, out / name)
    settings = yaml.safe_load((out / "serving.yaml").read_text())
    if args.system:
        settings["system"] = args.system
        (out / "serving.yaml").write_text(yaml.safe_dump(settings))
    bm25 = yaml.safe_load((REPO / "configs" / "bm25_tuned.yaml").read_text())
    tokenized = tokenize(product_texts(catalogue, bm25["fields"]), ids=True)
    BM25.build(tokenized, bm25["k1"], bm25["b"]).save(out / "bm25")
    faiss.write_index(build(docs, 48, 400, "fp16"), str(out / "dense.faiss"))
    fields = json.loads((out / "manifest.json").read_text())["built_from"]["fields"]
    token_store(
        product_texts(catalogue, fields),
        out / "reranker" / "tokenizer.json",
        settings["rerank_max_length"],
        out / "texts",
    )
    np.save(out / "product_ids.npy", catalogue["product_id"].to_numpy().astype("S"))
    write_titles(catalogue, out)
    queries[["query_id", "query"]].to_parquet(out / "queries.parquet")
    qrels.to_parquet(out / "qrels.parquet")
    pd.Series({"products": len(catalogue), "queries": len(queries)}).to_json(out / "size.json")
    print(out, len(catalogue), "products")


if __name__ == "__main__":
    main()
