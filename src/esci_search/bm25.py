"""BM25 over the US catalogue, using bm25s (Lucene variant)."""

from pathlib import Path

import bm25s
import numpy as np
import Stemmer

# Keeps one-character tokens such as the 8 in "size 8", which the bm25s default drops.
PATTERN = r"(?u)\b\w+\b"


def tokenize(texts: list[str], ids: bool):
    return bm25s.tokenize(
        texts,
        token_pattern=PATTERN,
        stopwords="en",
        stemmer=Stemmer.Stemmer("english"),
        return_ids=ids,
        show_progress=False,
    )


def top_k(scores: np.ndarray, k: int) -> np.ndarray:
    """Rows of the k best positive scores, best first; ties by row, which is product id order."""
    k = min(k, scores.size)
    found = np.argpartition(-scores, k - 1)[:k]
    found = found[scores[found] > 0]
    return found[np.lexsort((found, -scores[found]))]


class BM25:
    def __init__(self, index: bm25s.BM25) -> None:
        self.index = index

    @classmethod
    def build(cls, tokenized, k1: float, b: float) -> "BM25":
        index = bm25s.BM25(k1=k1, b=b, method="lucene")
        index.index(tokenized, show_progress=False)
        return cls(index)

    @classmethod
    def load(cls, path: Path, mmap: bool = True) -> "BM25":
        return cls(bm25s.BM25.load(path, mmap=mmap, show_progress=False))

    def save(self, path: Path) -> None:
        self.index.save(path, show_progress=False)

    def scores(self, query: str) -> np.ndarray:
        words = tokenize([query], ids=False)[0]
        if not words:  # only stopwords or punctuation; bm25s raises on an empty query
            return np.zeros(self.index.scores["num_docs"], dtype=np.float32)
        return self.index.get_scores(words)

    def search(self, query: str, k: int) -> tuple[np.ndarray, np.ndarray]:
        scores = self.scores(query)
        rows = top_k(scores, k)
        return rows, scores[rows]
