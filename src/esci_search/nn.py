"""PyTorch models: a CLS-pooled bi-encoder and a one-logit cross-encoder."""

from collections.abc import Iterator
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModel, AutoModelForSequenceClassification, AutoTokenizer

QUERY_PREFIX = (
    "Represent this sentence for searching relevant passages: "  # from the BGE model card
)
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


def autocast() -> torch.autocast:
    return torch.autocast(DEVICE, dtype=torch.bfloat16, enabled=DEVICE == "cuda")


def length_sorted_batches(lengths: list[int], size: int) -> Iterator[np.ndarray]:
    """Batches of similar length, longest first, so padding is small and memory peaks early."""
    by_length = np.argsort(-np.asarray(lengths), kind="stable")
    for start in range(0, len(by_length), size):
        yield by_length[start : start + size]


def tokenizer(path: Path | str):
    return AutoTokenizer.from_pretrained(path)


def load_bi(path: Path | str):
    return AutoModel.from_pretrained(path, dtype=torch.float32, attn_implementation="sdpa").to(
        DEVICE
    )


def load_cross(path: Path | str):
    model = AutoModelForSequenceClassification.from_pretrained(
        path, dtype=torch.float32, num_labels=1
    )
    return model.to(DEVICE)


def embed(model, batch: dict[str, torch.Tensor]) -> torch.Tensor:
    return torch.nn.functional.normalize(model(**batch).last_hidden_state[:, 0].float(), dim=-1)


@torch.inference_mode()
def encode(model, tok, texts: list[str], max_length: int, batch_size: int = 512) -> np.ndarray:
    model.eval()
    ids = tok(texts, truncation=True, max_length=max_length, return_token_type_ids=False)[
        "input_ids"
    ]
    out = np.empty((len(texts), model.config.hidden_size), dtype=np.float32)
    for rows in length_sorted_batches([len(i) for i in ids], batch_size):
        batch = tok.pad({"input_ids": [ids[r] for r in rows]}, return_tensors="pt").to(DEVICE)
        with autocast():
            out[rows] = embed(model, batch).cpu().numpy()
    return out


@torch.inference_mode()
def score_pairs(
    model, tok, queries: list[str], texts: list[str], max_length: int, batch_size: int = 512
) -> np.ndarray:
    """One logit per (query, product). Only the product side is truncated."""
    model.eval()
    out = np.empty(len(queries), dtype=np.float32)
    for start in range(0, len(queries), 400_000):  # bounds host memory for tokenised text
        q, t = queries[start : start + 400_000], texts[start : start + 400_000]
        enc = tok(q, t, truncation="only_second", max_length=max_length)
        for rows in length_sorted_batches([len(i) for i in enc["input_ids"]], batch_size):
            batch = tok.pad({k: [enc[k][r] for r in rows] for k in enc}, return_tensors="pt").to(
                DEVICE
            )
            with autocast():
                out[start + rows] = model(**batch).logits.squeeze(-1).float().cpu().numpy()
    return out
