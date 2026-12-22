"""Offline evaluation for ranking systems, with intervals by default."""

from .evaluate import compare_systems, evaluate_run, per_query_metrics
from .metrics import OFFICIAL_GAINS, SENSITIVITY_GAINS, evaluate_query, ndcg, order
from .protocols import Candidate, Reranker, Retriever, Scored
from .stats import Comparison, Interval, benjamini_hochberg, bootstrap, compare
from .store import Store
from .testlock import TestSplitLocked, git_commit, guard

__all__ = [
    "OFFICIAL_GAINS",
    "SENSITIVITY_GAINS",
    "Candidate",
    "Comparison",
    "Interval",
    "Reranker",
    "Retriever",
    "Scored",
    "Store",
    "TestSplitLocked",
    "benjamini_hochberg",
    "bootstrap",
    "compare",
    "compare_systems",
    "evaluate_query",
    "evaluate_run",
    "git_commit",
    "guard",
    "ndcg",
    "order",
    "per_query_metrics",
]
