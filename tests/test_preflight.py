from esci_search.engine import EngineConfig
from esci_search.frozen import differences
from esci_search.preflight import not_frozen, unequal


def test_baseline_may_only_differ_in_depth_and_weight():
    base = EngineConfig(system="fused_ce", rerank_depth=25, first_weight=1.0)
    other = base.model_copy(update={"rerank_depth": 50, "first_weight": 0.25})
    assert unequal(base, {"v0_final": other}) == []
    assert len(unequal(base, {"v2_s1": other})) == 2
    assert len(unequal(base, {"v0_final": base.model_copy(update={"ef_search": 10})})) == 1


def test_only_the_tagged_commit_may_run():
    assert not_frozen("a", "a") == []
    assert not_frozen("a", "b") and not_frozen("a", "") and not_frozen("a-dirty", "a")


def test_changed_missing_and_new_files_are_reported():
    want = {"same": "1", "changed": "1", "gone": "1"}
    assert len(differences(want, {"same": "1", "changed": "2", "new": "1"})) == 3
