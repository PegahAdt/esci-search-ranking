import pandas as pd
import pytest
from ranking_eval import Store, compare_systems, evaluate_run, per_query_metrics
from ranking_eval.evaluate import qrels_fingerprint


def test_replacing_a_topic_removes_facts_that_are_gone(tmp_path):
    store = Store(tmp_path / "r.sqlite")
    store.add_facts("t", {"old": (1.0, "ms", ""), "kept": (2.0, "ms", "")}, "c")
    store.add_fact("other", "x", 1.0, "ms", "", "c")
    store.add_facts("t", {"kept": (3.0, "ms", "")}, "c", replace_topic=True)
    assert store.facts("t") == {"kept": 3.0} and store.facts("other") == {"x": 1.0}


def scored(store, name, qrels):
    run = qrels[["query_id", "product_id"]].assign(score=[2.0, 1.0] * (len(qrels) // 2))
    identity = dict(system=name, variant="v", artifact="x", seed=0, config={})
    common = dict(split="dev", protocol="B", git_commit="c", job="j")
    evaluate_run(store, run, qrels, **identity, **common)


@pytest.fixture
def judged(tmp_path):
    ids = [str(q) for q in range(40)]
    store = Store(tmp_path / "r.sqlite")
    store.set_queries("dev", ids, {"half": ["x"] * 20 + ["y"] * 20})
    rows = [(q, p, label) for q in ids for p, label in (("a", "E"), ("b", "I"))]
    return store, ids, pd.DataFrame(rows, columns=["query_id", "product_id", "label"])


def compared(store):
    pair = dict(name="n", a=("a", "v"), b=("b", "v"), split="dev", protocol="B")
    return compare_systems(store, **pair, metric="ndcg@10", kind="exploratory", git_commit="c")


def test_systems_scored_on_different_labels_cannot_be_compared(judged):
    store, _, qrels = judged
    scored(store, "a", qrels)
    changed = qrels.copy()
    changed.loc[:1, "label"] = ["I", "E"]
    scored(store, "b", changed)
    with pytest.raises(ValueError, match="different judgments"):
        compared(store)


def test_the_order_of_the_labels_does_not_matter(judged):
    _, ids, qrels = judged
    shuffled = qrels.sample(frac=1, random_state=0)
    assert qrels_fingerprint(qrels, ids) == qrels_fingerprint(shuffled, ids)


def test_runs_from_before_label_hashes_give_a_warning(judged):
    store, _, qrels = judged
    scored(store, "a", qrels)
    scored(store, "b", qrels)
    store.db.execute("DROP TABLE run_judgments")
    with pytest.warns(UserWarning, match="2 runs have no record"):
        assert compared(store).delta == 0


def test_every_query_needs_judgments(judged):
    _, ids, qrels = judged
    run = qrels[["query_id", "product_id"]].assign(score=1.0)
    with pytest.raises(ValueError, match="no judgments"):
        per_query_metrics(run, qrels.iloc[:-2], ids, "B")


def test_bad_query_sets_are_refused(judged):
    store, ids, qrels = judged
    with pytest.raises(ValueError, match="twice"):
        store.set_queries("other", ["1", "1"], {})
    with pytest.raises(ValueError, match="one group per query"):
        store.set_queries("other", ["1", "2"], {"g": ["x"]})
    scored(store, "a", qrels)
    store.set_queries("dev", ids, {"half": ["x"] * 20 + ["y"] * 20})
    with pytest.raises(ValueError, match="cannot change"):
        store.set_queries("dev", ids, {"half": ["y"] * 20 + ["x"] * 20})
