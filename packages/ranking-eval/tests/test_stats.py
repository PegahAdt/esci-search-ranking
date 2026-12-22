import numpy as np
import pytest
from ranking_eval.stats import benjamini_hochberg, bootstrap, compare, permutation_p


def test_bootstrap_coverage_is_near_nominal():
    """Skewed data with known mean 0.2: 95% intervals should contain it about 95% of the time."""
    rng = np.random.default_rng(1)
    hits = 0
    for trial in range(400):
        ci = bootstrap(rng.beta(1, 4, size=300), resamples=1000, seed=trial)
        hits += ci.lo <= 0.2 <= ci.hi
    # Binomial standard error is 1.1 points, so 91.5-98 is about three of them either side.
    assert 0.915 <= hits / 400 <= 0.98


def test_permutation_p_is_uniform_under_the_null():
    rng = np.random.default_rng(2)
    p = np.array([permutation_p(rng.normal(size=80), 499, seed=i) for i in range(600)])
    for level in (0.05, 0.25, 0.5, 0.75):
        se = (level * (1 - level) / 600) ** 0.5
        assert abs((p <= level).mean() - level) < 3.5 * se


def test_permutation_exact_small_case():
    # Three equal differences: 2 of the 8 sign patterns are as extreme, so p is near 0.25.
    assert permutation_p(np.array([1.0, 1.0, 1.0]), 20_000) == pytest.approx(0.25, abs=0.02)
    assert permutation_p(np.zeros(10), 100) == 1.0


def test_compare_detects_and_orients_a_real_difference():
    rng = np.random.default_rng(3)
    b = rng.random(500)
    out = compare(b + 0.05 + rng.normal(0, 0.05, 500), b, resamples=2000)
    assert out.delta == pytest.approx(0.05, abs=0.01)
    assert out.lo > 0 and out.p < 0.001


def test_non_inferiority_uses_the_lower_bound():
    rng = np.random.default_rng(4)
    noisy = compare(rng.normal(0, 0.5, 100), np.zeros(100), resamples=1000)
    assert not noisy.non_inferior(0.005)  # no difference found is not equality
    tight = compare(rng.normal(0, 0.001, 100), np.zeros(100), resamples=1000)
    assert tight.non_inferior(0.005)


def test_benjamini_hochberg_worked_example():
    # Sorted 0.01, 0.02, 0.03, 0.5 with m=4: 0.04, 0.04, 0.04, 0.5.
    assert benjamini_hochberg([0.03, 0.01, 0.5, 0.02]) == pytest.approx([0.04, 0.04, 0.5, 0.04])
    assert benjamini_hochberg([]) == []


def test_undefined_queries_must_match():
    with pytest.raises(ValueError, match="undefined"):
        compare(np.array([1.0, np.nan]), np.array([1.0, 1.0]))
