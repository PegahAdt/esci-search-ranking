import math

import numpy as np
import pytest
from ranking_eval.metrics import (
    evaluate_query,
    ndcg,
    order,
    recall_exact,
    reciprocal_rank,
    share,
)

LABELS = {"a": "E", "b": "S", "c": "C", "d": "I"}


def test_ndcg_by_hand():
    # Ranking b, a: DCG = 0.1/1 + 1/log2(3). Ideal a, b, c, d: 1 + 0.1/log2(3) + 0.01/2.
    want = (0.1 + 1 / math.log2(3)) / (1 + 0.1 / math.log2(3) + 0.01 / 2)
    assert ndcg(["b", "a"], LABELS, k=10) == pytest.approx(want)
    assert ndcg(["a", "b", "c", "d"], LABELS) == 1.0


def test_ideal_uses_judged_items_that_were_not_retrieved():
    assert ndcg(["b"], LABELS, k=1) == pytest.approx(0.1)


def test_unjudged_items_push_judged_items_down():
    assert ndcg(["x", "a"], {"a": "E"}, k=10) == pytest.approx(1 / math.log2(3))
    out = evaluate_query(["x", "a"], {"a": "E"}, "B")
    assert out["ndcg@10_condensed"] == 1.0
    assert out["unjudged@5"] == 0.5
    assert out["irrelevant@5"] == 0.0


def test_no_exact_item():
    labels = {"a": "S", "b": "I"}
    out = evaluate_query(["a", "b"], labels, "B")
    assert out["mrr@10"] == 0 and out["exact@1"] == 0
    assert math.isnan(out["recall@100"])
    assert out["ndcg@10"] == 1.0
    assert ndcg(["b"], {"b": "I"}) == 0.0


def test_empty_and_short_lists():
    out = evaluate_query([], LABELS, "B")
    assert out["ndcg@10"] == 0 and out["irrelevant@5"] == 0 and out["recall@100"] == 0
    assert share(["d", "a"], LABELS, 5, "I") == 0.5


def test_ties_and_duplicates_are_deterministic():
    assert order([("b", 1.0), ("a", 1.0), ("c", 2.0), ("a", 0.5)]) == ["c", "a", "b"]
    assert order([("a", 1.0), ("c", 2.0), ("b", 1.0)]) == ["c", "a", "b"]
    with pytest.raises(ValueError, match="duplicates"):
        evaluate_query(["a", "a"], LABELS, "B")


def test_mrr_and_recall():
    assert reciprocal_rank(["d", "b", "a"], LABELS, 10) == pytest.approx(1 / 3)
    assert reciprocal_rank(["d", "b", "a"], LABELS, 2) == 0
    assert recall_exact(["a", "x"], {"a": "E", "b": "E"}, 100) == 0.5


def test_protocol_a_refuses_a_different_candidate_set():
    with pytest.raises(ValueError, match="exactly the judged"):
        evaluate_query(["a"], LABELS, "A")


def test_against_trec_eval_and_ir_measures():
    """trec_eval's ndcg uses linear gains and log2 discount, so gains x100 give the same ratio."""
    import ir_measures
    import pytrec_eval
    from ir_measures import RR, nDCG

    rng = np.random.default_rng(7)
    scaled = {"E": 100, "S": 10, "C": 1, "I": 0}
    qrels, runs, labels = {}, {}, {}
    for q in range(200):
        docs = [f"d{i:03d}" for i in range(rng.integers(3, 60))]
        judged = [d for d in docs if rng.random() < 0.6] or docs[:1]
        labels[str(q)] = {d: str(rng.choice(list("ESCI"))) for d in judged}
        qrels[str(q)] = {d: scaled[x] for d, x in labels[str(q)].items()}
        retrieved = [d for d in docs if rng.random() < 0.8] or docs[:1]
        scores = rng.permutation(len(retrieved)).astype(float)  # distinct, so no tie rules
        runs[str(q)] = dict(zip(retrieved, scores.tolist(), strict=True))
    trec = pytrec_eval.RelevanceEvaluator(qrels, {"ndcg_cut.10", "ndcg"}).evaluate(runs)
    rr = {m.query_id: m.value for m in ir_measures.iter_calc([RR(rel=100) @ 10], qrels, runs)}
    nd = {m.query_id: m.value for m in ir_measures.iter_calc([nDCG @ 10], qrels, runs)}
    for q, run in runs.items():
        ranking = order(run.items())
        assert ndcg(ranking, labels[q], k=10) == pytest.approx(trec[q]["ndcg_cut_10"], abs=1e-4)
        assert ndcg(ranking, labels[q], k=10) == pytest.approx(nd[q], abs=1e-4)
        assert ndcg(ranking, labels[q]) == pytest.approx(trec[q]["ndcg"], abs=1e-4)
        assert reciprocal_rank(ranking, labels[q], 10) == pytest.approx(rr[q], abs=1e-4)


def test_protocol_b_ignores_everything_below_rank_200():
    padding = [f"x{i}" for i in range(200)]
    out = evaluate_query([*padding, "a"], {"a": "E"}, "B")
    assert out["ndcg@10_condensed"] == 0
    assert evaluate_query([*padding[:199], "a"], {"a": "E"}, "B")["ndcg@10_condensed"] == 1
