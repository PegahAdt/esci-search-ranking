"""The two interfaces a system can implement, plus the types they exchange."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Candidate:
    product_id: str
    text: str = ""


@dataclass(frozen=True)
class Scored:
    product_id: str
    score: float


class Reranker(Protocol):
    """Protocol A: order the judged products of one query."""

    def rank(self, query: str, candidates: list[Candidate]) -> list[Scored]: ...


class Retriever(Protocol):
    """Protocol B: find products in the whole catalogue."""

    def retrieve(self, query: str, k: int) -> list[Scored]: ...
