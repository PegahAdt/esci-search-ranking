import numpy as np

from esci_search.gate import FEATURES, probability
from esci_search.loadtest_variant import threshold_for


def test_threshold_gives_the_wanted_share():
    n = len(FEATURES)
    gate = {"mean": [0.0] * n, "scale": [1.0] * n, "coef": [0.3] * n, "intercept": 0.1}
    x = np.random.default_rng(0).normal(size=(400, n))
    p = np.array([probability(gate, row) for row in x])
    for share in (0.0, 0.25, 0.5, 1.0):
        assert np.mean(p >= threshold_for(gate, x, share)) == share
