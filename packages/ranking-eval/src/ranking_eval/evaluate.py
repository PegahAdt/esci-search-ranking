"""Turn a ranking file into per-query metrics, intervals and paired comparisons."""

from collections.abc import Mapping
from typing import Any

import numpy as np
import pandas as pd

from .metrics import METRICS_A, METRICS_B, evaluate_query, order
from .stats import Comparison, Floats, Interval, bootstrap, compare
from .store import Store

RUN_COLUMNS = ["query_id", "product_id", "score"]


def per_query_metrics(
    run: pd.DataFrame, qrels: pd.DataFrame, query_ids: list[str], protocol: str
) -> dict[str, Floats]:
    """`run` has query_id, product_id, score. `qrels` has query_id, product_id, label."""
    names = METRICS_A if protocol == "A" else METRICS_B
    if run["score"].isna().any():
        raise ValueError("run contains NaN scores")
    if qrels.duplicated(["query_id", "product_id"]).any():
        raise ValueError("a product is judged twice for one query")
    known = set(query_ids)
    if not set(run["query_id"]) <= known:
        raise ValueError("run contains queries outside this split")
    labels: dict[str, dict[str, str]] = {q: {} for q in query_ids}
    for q, p, label in zip(qrels["query_id"], qrels["product_id"], qrels["label"], strict=True):
        if q in labels:
            labels[q][p] = label
    ranked: dict[str, list[tuple[str, float]]] = {q: [] for q in query_ids}
    for q, p, score in zip(run["query_id"], run["product_id"], run["score"], strict=True):
        ranked[q].append((p, score))
    rows = [evaluate_query(order(ranked[q]), labels[q], protocol) for q in query_ids]
    return {name: np.array([row[name] for row in rows], dtype=np.float64) for name in names}


def intervals(
    per_query: Mapping[str, Floats], slices: Mapping[str, list[str]], resamples: int = 10_000
) -> dict[tuple[str, str], Interval]:
    """Overall and per-slice intervals. A slice is named `column=value`."""
    out: dict[tuple[str, str], Interval] = {}
    for metric, values in per_query.items():
        out[(metric, "all")] = bootstrap(values, resamples)
        for column, assigned in slices.items():
            groups = np.asarray(assigned)
            for group in np.unique(groups):
                part = values[groups == group]
                if (~np.isnan(part)).sum() >= 2:
                    out[(metric, f"{column}={group}")] = bootstrap(part, resamples)
    return out


def evaluate_run(
    store: Store,
    run: pd.DataFrame,
    qrels: pd.DataFrame,
    *,
    split: str,
    protocol: str,
    **identity: Any,
) -> str:
    query_ids, slices = store.queries(split)
    scores = per_query_metrics(run, qrels, query_ids, protocol)
    return store.add_run(
        split=split,
        protocol=protocol,
        metrics=intervals(scores, slices),
        per_query=scores,
        **identity,
    )


def compare_systems(
    store: Store,
    *,
    name: str,
    a: tuple[str, str],
    b: tuple[str, str],
    split: str,
    protocol: str,
    metric: str,
    kind: str,
    git_commit: str,
    with_slices: bool = False,
) -> Comparison:
    """Compare seed-averaged per-query scores of a and b. All slice tests of a split form one BH family."""
    seeds_a = store.seed_matrix(*a, split, protocol, metric)
    seeds_b = store.seed_matrix(*b, split, protocol, metric)
    mean_a, mean_b = seeds_a.mean(axis=0), seeds_b.mean(axis=0)
    # Largest seed-to-seed range of either system's mean: a smaller delta counts as no effect.

    def spread(keep: Any = slice(None)) -> float | None:
        """Largest seed-to-seed range of either system's mean. Unknown, not 0, with one seed."""
        ranges = [
            float(np.ptp(np.nanmean(m[:, keep], axis=1))) for m in (seeds_a, seeds_b) if len(m) > 1
        ]
        return max(ranges) if ranges else None

    shared: dict[str, Any] = dict(
        run_ids=store.run_ids(*a, split, protocol) + store.run_ids(*b, split, protocol),
        git_commit=git_commit,
        name=name,
        split=split,
        protocol=protocol,
        metric=metric,
        a="/".join(a),
        b="/".join(b),
    )
    overall = compare(mean_a, mean_b)
    store.add_comparison(**shared, slice_="all", kind=kind, result=overall, seed_spread=spread())
    if with_slices:
        _, slices = store.queries(split)
        for column, assigned in slices.items():
            groups = np.asarray(assigned)
            for group in np.unique(groups):
                keep = groups == group
                if keep.sum() >= 30:
                    result = compare(mean_a[keep], mean_b[keep])
                    store.add_comparison(
                        **shared,
                        slice_=f"{column}={group}",
                        kind="exploratory",
                        result=result,
                        seed_spread=spread(keep),
                    )
        store.adjust_slices(split)
    return overall
