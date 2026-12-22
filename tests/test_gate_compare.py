import importlib.util
from pathlib import Path

import pytest

path = Path(__file__).parents[1] / "scripts" / "gate_compare.py"
spec = importlib.util.spec_from_file_location("gate_compare", path)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)

OK = {
    "ndcg@10": 0.70,
    "search_ndcg@10": 0.60,
    "bm25_recall@100": 0.80,
    "dense_recall@100": 0.85,
    "irrelevant@5": 0.10,
    "p95_ms": 100.0,
}


@pytest.mark.parametrize(
    ("change", "passes"),
    [
        ({}, True),
        ({"ndcg@10": 0.6951}, True),
        ({"ndcg@10": 0.6949}, False),
        ({"irrelevant@5": 0.1001}, False),
        ({"irrelevant@5": 0.09}, True),
        ({"search_ndcg@10": 0.594}, False),
        ({"bm25_recall@100": 0.794}, False),
        ({"dense_recall@100": 0.844}, False),
        ({"p95_ms": 114.0}, True),
        ({"p95_ms": 116.0}, False),
    ],
)
def test_thresholds(change, passes):
    assert all(row[-1] for row in gate.verdicts(OK, OK, {**OK, **change})) is passes


def test_slow_decline_is_caught_by_the_committed_baseline():
    base = {**OK, "ndcg@10": 0.696}
    head = {**OK, "ndcg@10": 0.693}
    assert not all(row[-1] for row in gate.verdicts(OK, base, head))


def test_a_missing_stage_fails():
    head = {k: v for k, v in OK.items() if k != "bm25_recall@100"}
    assert not all(row[-1] for row in gate.verdicts(OK, OK, head))
