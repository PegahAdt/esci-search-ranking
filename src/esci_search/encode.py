"""Embed the catalogue and queries, and write exact-search ranking files."""

import argparse
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from . import nn
from .data import judged_rows, load_catalogue, load_split, to_run
from .paths import RUNS
from .provenance import fingerprint, stamp, text_settings
from .text import product_texts


def exact_search(
    queries: np.ndarray, catalogue: np.ndarray, k: int
) -> tuple[np.ndarray, np.ndarray]:
    """Brute-force inner product on the GPU. This is the reference that HNSW is judged against."""
    # Full precision: in float16 many scores tie and the order inside the top 10 changes.
    docs = torch.from_numpy(catalogue).to(nn.DEVICE).float()
    rows, scores = [], []
    for start in range(0, len(queries), 256):
        q = torch.from_numpy(queries[start : start + 256]).to(nn.DEVICE, docs.dtype)
        best = (q @ docs.T).float().topk(k, dim=1)
        rows.append(best.indices.cpu().numpy())
        scores.append(best.values.cpu().numpy())
    return np.concatenate(rows), np.concatenate(scores)


def write_runs(
    out: Path,
    split: str,
    queries: pd.DataFrame,
    qrels: pd.DataFrame,
    ids: pd.Series,
    q_emb: np.ndarray,
    docs: np.ndarray,
    rows: np.ndarray,
    scores: np.ndarray,
) -> None:
    names = list(queries["query_id"])
    pools = judged_rows(qrels, ids)
    pools = {q: pools[q] for q in names}
    pool_scores = {q: docs[pools[q]].astype(np.float32) @ q_emb[i] for i, q in enumerate(names)}
    to_run(pools, pool_scores, ids).to_parquet(out / f"{split}.A.parquet")
    to_run(
        dict(zip(names, rows, strict=True)), dict(zip(names, scores, strict=True)), ids
    ).to_parquet(out / f"{split}.B.parquet")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--split", action="append", required=True)
    parser.add_argument("--fields", default="title_brand_bullets")
    parser.add_argument("--max-length", type=int, default=128)
    parser.add_argument("--k", type=int, default=200)
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--reason", default="")
    args = parser.parse_args()
    out = RUNS / args.name
    out.mkdir(parents=True, exist_ok=True)
    model, tok = nn.load_bi(args.model), nn.tokenizer(args.model)
    catalogue = load_catalogue()
    fields, max_length = text_settings(Path(args.model), args.fields, args.max_length)
    path, key_path = out / "catalogue.npy", out / "catalogue.key"
    key = fingerprint(Path(args.model), fields, max_length)
    if path.exists() and key_path.exists() and key_path.read_text() == key:
        docs = np.load(path)
    else:
        start = time.time()
        docs = nn.encode(model, tok, product_texts(catalogue, fields), max_length)
        docs = docs.astype(np.float16)
        np.save(path, docs)
        key_path.write_text(key)
        print(f"encoded {len(docs)} products in {time.time() - start:.0f}s", flush=True)
    for split in args.split:
        queries, qrels = load_split(split, args.final, args.reason)
        q_emb = nn.encode(model, tok, [nn.QUERY_PREFIX + q for q in queries["query"]], 64)
        np.save(out / f"{split}.queries.npy", q_emb)
        rows, scores = exact_search(q_emb, docs, args.k)
        write_runs(out, split, queries, qrels, catalogue["product_id"], q_emb, docs, rows, scores)
        stamp(out)
        print(split, "done", flush=True)


if __name__ == "__main__":
    main()
