from ranking_eval import Store


def test_replacing_a_topic_removes_facts_that_are_gone(tmp_path):
    store = Store(tmp_path / "r.sqlite")
    store.add_facts("t", {"old": (1.0, "ms", ""), "kept": (2.0, "ms", "")}, "c")
    store.add_fact("other", "x", 1.0, "ms", "", "c")
    store.add_facts("t", {"kept": (3.0, "ms", "")}, "c", replace_topic=True)
    assert store.facts("t") == {"kept": 3.0} and store.facts("other") == {"x": 1.0}
