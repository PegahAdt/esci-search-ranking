"""Intervals and tests. Everything resamples queries, because queries are the independent unit."""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

Floats = NDArray[np.float64]
_CHUNK = 500


@dataclass(frozen=True)
class Interval:
    value: float
    lo: float
    hi: float
    n: int


@dataclass(frozen=True)
class Comparison:
    """Difference a - b on the same queries."""

    delta: float
    lo: float
    hi: float
    p: float
    n: int

    def non_inferior(self, margin: float) -> bool:
        return self.lo > -margin


def _clean(values: Floats) -> Floats:
    values = np.asarray(values, dtype=np.float64)
    values = values[~np.isnan(values)]
    if values.size == 0:
        raise ValueError("no defined values")
    return values


def bootstrap_means(values: Floats, resamples: int, seed: int) -> Floats:
    rng = np.random.default_rng(seed)
    n = values.size
    means = np.empty(resamples)
    for start in range(0, resamples, _CHUNK):
        stop = min(start + _CHUNK, resamples)
        means[start:stop] = values[rng.integers(0, n, size=(stop - start, n))].mean(axis=1)
    return means


def bootstrap(
    values: Floats, resamples: int = 10_000, level: float = 0.95, seed: int = 0
) -> Interval:
    """Percentile bootstrap interval of the mean over queries."""
    values = _clean(values)
    tail = (1 - level) / 2
    lo, hi = np.quantile(bootstrap_means(values, resamples, seed), [tail, 1 - tail])
    return Interval(float(values.mean()), float(lo), float(hi), values.size)


def permutation_p(diffs: Floats, permutations: int = 10_000, seed: int = 0) -> float:
    """Two-sided paired test. Under the null each query's difference could have either sign."""
    diffs = _clean(diffs)
    rng = np.random.default_rng(seed)
    observed = abs(diffs.sum())
    # Tolerance: a permutation equal to the observed value must count, despite rounding.
    limit = observed - 1e-9 * max(1.0, float(np.abs(diffs).sum()))
    hits = 0
    for start in range(0, permutations, _CHUNK):
        rows = min(_CHUNK, permutations - start)
        signs = rng.integers(0, 2, size=(rows, diffs.size), dtype=np.int8) * 2 - 1
        hits += int((np.abs(signs @ diffs) >= limit).sum())
    return (hits + 1) / (permutations + 1)


def compare(a: Floats, b: Floats, resamples: int = 10_000, seed: int = 0) -> Comparison:
    a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    if a.shape != b.shape:
        raise ValueError("systems must be scored on the same queries")
    if not np.array_equal(np.isnan(a), np.isnan(b)):
        raise ValueError("metric is undefined for different queries in the two systems")
    diffs = _clean(a - b)
    ci = bootstrap(diffs, resamples, seed=seed)
    return Comparison(ci.value, ci.lo, ci.hi, permutation_p(diffs, resamples, seed), ci.n)


def benjamini_hochberg(p_values: list[float]) -> list[float]:
    """Adjusted p-values, in the input order."""
    p = np.asarray(p_values, dtype=np.float64)
    m = p.size
    if m == 0:
        return []
    by_size = np.argsort(p)
    scaled = p[by_size] * m / np.arange(1, m + 1)
    adjusted = np.minimum(np.minimum.accumulate(scaled[::-1])[::-1], 1.0)
    out = np.empty(m)
    out[by_size] = adjusted
    return [float(x) for x in out]
