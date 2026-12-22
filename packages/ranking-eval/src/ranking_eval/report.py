"""Markdown tables straight from the store."""

import numpy as np

from .metrics import METRICS_A, METRICS_B
from .stats import bootstrap
from .store import Store


def table(header: list[str], rows: list[list[str]]) -> str:
    lines = [header, ["---"] * len(header), *rows]
    return "\n".join("| " + " | ".join(line) + " |" for line in lines)


def systems_table(
    store: Store, split: str, protocol: str, metrics: list[str] | None = None, slice_: str = "all"
) -> str:
    """One row per system, seed-averaged per query and then bootstrapped."""
    chosen = metrics or list(METRICS_A if protocol == "A" else METRICS_B)
    systems = store.db.execute(
        "SELECT system, variant, artifact, COUNT(*) FROM runs WHERE split=? AND protocol=?"
        " AND active=1 GROUP BY system, variant ORDER BY system, MIN(created)",
        (split, protocol),
    ).fetchall()
    keep = None
    if slice_ != "all":
        column, value = slice_.split("=", 1)
        keep = np.asarray(store.queries(split)[1][column]) == value
    rows = []
    for system, variant, artifact, seeds in systems:
        row = [f"{system} {variant}", artifact, str(seeds)]
        for metric in chosen:
            values = store.seed_matrix(system, variant, split, protocol, metric).mean(axis=0)
            ci = bootstrap(values if keep is None else values[keep])
            row.append(f"{ci.value:.4f} [{ci.lo:.4f}, {ci.hi:.4f}]")
        rows.append(row)
    return table(["System", "Artifact", "Seeds", *chosen], rows)


def comparisons_table(store: Store, split: str, slices: bool = False, margin: float = 0.005) -> str:
    rows = []
    query = (
        "SELECT name, protocol, metric, slice, a, b, kind, delta, lo, hi, p, p_adj, n_tests,"
        " seed_spread, n FROM comparisons WHERE split=? AND (slice='all') = ?"
        " ORDER BY kind DESC, name, protocol DESC, metric, slice"
    )
    for r in store.db.execute(query, (split, not slices)):
        name, protocol, metric, slice_, a, b, kind, delta, lo, hi, p, p_adj, m, spread, n = r
        rows.append(
            [name, protocol, metric, slice_, a, b, kind, f"{delta:+.4f} [{lo:+.4f}, {hi:+.4f}]"]
            + [f"{p:.4f}", "" if p_adj is None else f"{p_adj:.4f} (m={m})"]
            + [
                ""
                if spread is None
                else f"{spread:.4f}" + (" (delta inside)" if abs(delta) <= spread else ""),
                "yes" if lo > -margin else "no",
                str(n),
            ]
        )
    header = ["Comparison", "Protocol", "Metric", "Slice", "a", "b", "Kind", "a - b [95% CI]"]
    header += ["p", "p adjusted", "Seed spread", f"Lower bound > -{margin}", "Queries"]
    return table(header, rows)
