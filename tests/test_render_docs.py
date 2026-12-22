import importlib.util
from pathlib import Path

import pytest
from ranking_eval import Store

path = Path(__file__).parents[1] / "scripts" / "render_docs.py"
spec = importlib.util.spec_from_file_location("render_docs", path)
render_docs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(render_docs)


@pytest.fixture
def renderer(tmp_path):
    store = Store(tmp_path / "r.sqlite")
    store.add_fact("load", "p95", 431.26, "ms", "4 cores", "c")
    return render_docs.Renderer(store)


def test_facts_are_formatted(renderer):
    assert renderer.render("p95 {{fact load|p95|.0f}} ms on {{context load|p95}}") == (
        "p95 431 ms on 4 cores"
    )


def test_a_missing_number_is_an_error(renderer):
    with pytest.raises(KeyError):
        renderer.render("{{fact load|p99|.0f}}")


def test_an_unknown_placeholder_is_an_error(renderer):
    with pytest.raises(ValueError, match="unknown placeholder"):
        renderer.render("{{oops x}}")


def test_slice_comparisons_quote_the_adjusted_p(renderer):
    db = renderer.store.db
    row = ("7 vs 3", "dev", "B", "ndcg@10", "brand=brand", "7/x", "3/y", "exploratory")
    db.execute(
        "INSERT INTO comparisons (name, split, protocol, metric, slice, a, b, kind,"
        " delta, lo, hi, p, p_adj, n, git_commit, created, run_ids)"
        " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (*row, 0.02, 0.01, 0.03, 0.001, 0.004, 223, "c", "now", "[]"),
    )
    text = renderer.render("{{cmpslice 7 vs 3|dev|B|ndcg@10|brand=brand}}")
    assert text == "+0.0200 [+0.0100, +0.0300], BH-adjusted p = 0.0040, n = 223"
    with pytest.raises(KeyError):
        renderer.render("{{cmpslice 7 vs 3|dev|B|ndcg@10|brand=generic}}")
