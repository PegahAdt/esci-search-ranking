"""Reciprocal rank fusion and reranking of the head of a list. Plain NumPy, used in serving too."""

import numpy as np


def rrf(
    lists: list[np.ndarray], weights: list[float], k: float = 60.0
) -> tuple[np.ndarray, np.ndarray]:
    """Fuse ranked lists of catalogue rows. Score = sum of weight / (k + rank), rank from 1.

    A row found by several lists appears once, with its contributions added.
    """
    rows = np.concatenate(lists)
    parts = [w / (k + np.arange(1, len(x) + 1)) for x, w in zip(lists, weights, strict=True)]
    unique, inverse = np.unique(rows, return_inverse=True)
    scores = np.bincount(inverse, weights=np.concatenate(parts), minlength=len(unique))
    best = np.lexsort((unique, -scores))
    return unique[best], scores[best]


def rerank_head(
    rows: np.ndarray, head_scores: np.ndarray, first_weight: float = 0.0, k: float = 60.0
) -> tuple[np.ndarray, np.ndarray]:
    """Reorder the first len(head_scores) rows by the new score and leave the tail as it was.

    With `first_weight` > 0 the head is ordered by reciprocal rank fusion of the new order (weight
    1) and the order it came in. Returned scores strictly preserve the tail below the head.
    """
    n = len(head_scores)
    if first_weight > 0 and n:
        new_rank = np.empty(n)
        new_rank[np.lexsort((rows[:n], -head_scores))] = np.arange(1, n + 1)
        head_scores = 1 / (k + new_rank) + first_weight / (k + np.arange(1, n + 1))
    best = np.lexsort((rows[:n], -head_scores))
    floor = head_scores.min() if n else 0.0
    tail = floor - 1.0 - np.arange(len(rows) - n)
    return np.concatenate([rows[:n][best], rows[n:]]), np.concatenate([head_scores[best], tail])
