"""Per-query ranking metrics for ESCI labels.

Conventions, all covered by tests:
- Gains are linear and the discount is 1 / log2(rank + 1), with ranks starting at 1.
- The ideal ranking uses every judged product of the query, retrieved or not.
- A query whose ideal DCG is 0 scores nDCG = 0, as trec_eval does.
- Ties are broken by product id, ascending. A repeated product keeps its best-scored position.
- Protocol B looks at the first 200 products only. Without a common depth, a system that returns
  a longer list would gain on the condensed metric for that reason alone.
- Unjudged products have gain 0 and are neither Exact nor Irrelevant.
- `Irrelevant@k` and `Unjudged@k` divide by the number of slots actually filled, up to k.
- Recall is undefined (NaN) for a query with no Exact product and is left out of the mean.
- MRR and Exact@1 are 0 for a query with no Exact product.
"""

from collections.abc import Iterable, Mapping, Sequence

import numpy as np

OFFICIAL_GAINS: Mapping[str, float] = {"E": 1.0, "S": 0.1, "C": 0.01, "I": 0.0}
SENSITIVITY_GAINS: Mapping[str, float] = {"E": 1.0, "S": 0.3, "C": 0.1, "I": 0.0}

METRICS_A = (
    "ndcg@10",
    "ndcg_full",
    "ndcg@10_sens",
    "mrr@10",
    "exact@1",
    "irrelevant@5",
)
METRICS_B = (
    "ndcg@10",
    "ndcg@10_sens",
    "ndcg@10_condensed",
    "recall@100",
    "recall@200",
    "mrr@10",
    "exact@1",
    "irrelevant@5",
    "unjudged@5",
    "unjudged@10",
    "empty",
)


DEPTH_B = 200


def order(items: Iterable[tuple[str, float]]) -> list[str]:
    """Sort by score descending, then product id ascending, and drop repeats."""
    ranked = sorted(items, key=lambda item: (-item[1], item[0]))
    return list(dict.fromkeys(product_id for product_id, _ in ranked))


def dcg(gains: Sequence[float]) -> float:
    return float(sum(g / np.log2(rank + 1) for rank, g in enumerate(gains, start=1)))


def ndcg(
    ranking: Sequence[str],
    labels: Mapping[str, str],
    gains: Mapping[str, float] = OFFICIAL_GAINS,
    k: int | None = None,
) -> float:
    got = [gains[labels[p]] if p in labels else 0.0 for p in ranking[:k]]
    ideal = sorted((gains[label] for label in labels.values()), reverse=True)[:k]
    best = dcg(ideal)
    return dcg(got) / best if best > 0 else 0.0


def reciprocal_rank(ranking: Sequence[str], labels: Mapping[str, str], k: int) -> float:
    for rank, product_id in enumerate(ranking[:k], start=1):
        if labels.get(product_id) == "E":
            return 1.0 / rank
    return 0.0


def recall_exact(ranking: Sequence[str], labels: Mapping[str, str], k: int) -> float:
    exact = {p for p, label in labels.items() if label == "E"}
    if not exact:
        return float("nan")
    return len(exact.intersection(ranking[:k])) / len(exact)


def share(ranking: Sequence[str], labels: Mapping[str, str], k: int, label: str | None) -> float:
    """Share of the top-k slots holding `label`. `None` means unjudged."""
    top = ranking[:k]
    return sum(labels.get(p) == label for p in top) / len(top) if top else 0.0


def evaluate_query(
    ranking: Sequence[str], labels: Mapping[str, str], protocol: str
) -> dict[str, float]:
    """All metrics of one protocol for one query. `ranking` must already be ordered."""
    if protocol == "B":
        ranking = ranking[:DEPTH_B]
    if len(set(ranking)) != len(ranking):
        raise ValueError("ranking contains duplicates; call order() first")
    out = {
        "ndcg@10": ndcg(ranking, labels, k=10),
        "ndcg@10_sens": ndcg(ranking, labels, SENSITIVITY_GAINS, k=10),
        "mrr@10": reciprocal_rank(ranking, labels, 10),
        "exact@1": float(bool(ranking) and labels.get(ranking[0]) == "E"),
        "irrelevant@5": share(ranking, labels, 5, "I"),
    }
    if protocol == "A":
        if set(ranking) != set(labels):
            raise ValueError("protocol A needs a ranking of exactly the judged products")
        out["ndcg_full"] = ndcg(ranking, labels)
    elif protocol == "B":
        condensed = [p for p in ranking if p in labels]
        out["ndcg@10_condensed"] = ndcg(condensed, labels, k=10)
        out["recall@100"] = recall_exact(ranking, labels, 100)
        out["recall@200"] = recall_exact(ranking, labels, 200)
        out["unjudged@5"] = share(ranking, labels, 5, None)
        out["unjudged@10"] = share(ranking, labels, 10, None)
        out["empty"] = float(not ranking)
    else:
        raise ValueError(f"unknown protocol {protocol!r}")
    return out
