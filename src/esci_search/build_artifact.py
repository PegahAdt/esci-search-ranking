"""Assemble a self-contained serving directory: indices, ONNX models, token store, settings."""

import argparse
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from tokenizers import Tokenizer

from .data import load_catalogue
from .engine import EngineConfig
from .paths import WORK
from .text import product_texts


def token_store(texts: list[str], tokenizer: Path, limit: int, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    tok = Tokenizer.from_file(str(tokenizer))
    tok.no_padding()
    tok.enable_truncation(limit)
    parts, lengths = [], []
    for start in range(0, len(texts), 50_000):
        for enc in tok.encode_batch(texts[start : start + 50_000], add_special_tokens=False):
            parts.append(np.array(enc.ids, dtype=np.uint16))
            lengths.append(len(enc.ids))
    np.save(out / "tokens.npy", np.concatenate(parts))
    np.save(out / "token_offsets.npy", np.concatenate([[0], np.cumsum(lengths)]).astype(np.int64))


def write_titles(catalogue: pd.DataFrame, out: Path) -> None:
    titles = [t.encode() for t in product_texts(catalogue, "title")]
    np.save(out / "titles.npy", np.frombuffer(b"".join(titles), dtype=np.uint8))
    np.save(out / "title_offsets.npy", np.cumsum([0, *map(len, titles)]).astype(np.int64))


def link(source: Path, target: Path) -> None:
    """Hard link where possible: same bytes, no extra disk."""
    target.parent.mkdir(parents=True, exist_ok=True)
    target.unlink(missing_ok=True)
    try:
        target.hardlink_to(source)
    except OSError:
        shutil.copy(source, target)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("--bm25", required=True)
    parser.add_argument("--dense-index", help="name of a .faiss file in indices/")
    parser.add_argument("--encoder", help="directory in onnx/")
    parser.add_argument("--reranker", help="directory in onnx/")
    parser.add_argument("--fields", default="title_brand", help="text the reranker reads")
    parser.add_argument("--gate", type=Path)
    parser.add_argument("--settings", type=json.loads, default={})
    args = parser.parse_args()
    out = WORK / "serving" / args.name
    out.mkdir(parents=True, exist_ok=True)
    (out / "gate.json").unlink(missing_ok=True)  # it was fitted on the previous models
    settings = EngineConfig.model_validate(args.settings)
    (out / "serving.yaml").write_text(yaml.safe_dump(settings.model_dump()))
    catalogue = load_catalogue()
    np.save(out / "product_ids.npy", catalogue["product_id"].to_numpy().astype("S"))
    write_titles(catalogue, out)
    for file in (WORK / "indices" / args.bm25).iterdir():
        link(file, out / "bm25" / file.name)
    if args.dense_index:
        link(WORK / "indices" / f"{args.dense_index}.faiss", out / "dense.faiss")
    encoder_model = f"model.{settings.encoder_precision}.onnx"
    for part, source, model in (
        ("encoder", args.encoder, encoder_model),
        ("reranker", args.reranker, "model.int8.onnx"),
    ):
        if source:
            for file in (model, "tokenizer.json"):
                link(WORK / "onnx" / source / file, out / part / file)
    if args.reranker:
        token_store(
            product_texts(catalogue, args.fields),
            out / "reranker" / "tokenizer.json",
            settings.rerank_max_length,
            out / "texts",
        )
    if args.gate:
        shutil.copy(args.gate, out / "gate.json")
    sizes = {p.relative_to(out).as_posix(): p.stat().st_size for p in out.rglob("*") if p.is_file()}
    (out / "manifest.json").write_text(
        json.dumps({"built_from": vars(args) | {"gate": str(args.gate)}, "bytes": sizes}, indent=1)
    )
    print(out, f"{sum(sizes.values()) / 1e9:.2f} GB")


if __name__ == "__main__":
    main()
