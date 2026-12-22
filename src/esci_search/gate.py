"""The gate: predict, before reranking, whether reranking will help this query.

Serving needs only `features` and `probability`; both are plain NumPy.
"""

import numpy as np

FEATURES = [
    "bm25_top", "bm25_margin", "bm25_entropy",
    "dense_top", "dense_margin", "dense_entropy",
    "fused_top", "fused_margin", "fused_entropy",
    "overlap_10", "overlap_50", "query_tokens", "bm25_candidates",
]  # fmt: skip


def entropy(scores: np.ndarray, k: int = 10) -> float:
    """Entropy of the softmax over the top k, after scaling. High = no clear winner."""
    top = scores[:k].astype(np.float64)
    if len(top) < 2:
        return 0.0
    z = (top - top.mean()) / (top.std() + 1e-9)
    p = np.exp(z - z.max())
    p /= p.sum()
    return float(-(p * np.log(p + 1e-12)).sum())


def shape(scores: np.ndarray) -> list[float]:
    top = float(scores[0]) if len(scores) else 0.0
    second = float(scores[1]) if len(scores) > 1 else 0.0
    return [top, top - second, entropy(scores)]


def features(query: str, lists: dict, rows: np.ndarray, scores: np.ndarray) -> np.ndarray:
    """Everything here is known before the reranker runs."""
    bm25, dense = lists["bm25"], lists["dense"]
    overlap = [len(np.intersect1d(bm25[0][:k], dense[0][:k])) / k for k in (10, 50)]
    values = shape(bm25[1]) + shape(dense[1]) + shape(scores)
    return np.array([*values, *overlap, len(query.split()), len(bm25[0])], dtype=np.float64)


def probability(gate: dict, x: np.ndarray) -> float:
    """Logistic regression stored as JSON: standardise, weigh, add, squash."""
    z = (x - np.array(gate["mean"])) / np.array(gate["scale"])
    return float(1 / (1 + np.exp(-(z @ np.array(gate["coef"]) + gate["intercept"]))))
