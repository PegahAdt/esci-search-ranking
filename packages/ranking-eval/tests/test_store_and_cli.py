import json

import numpy as np
import pandas as pd
import pytest
from ranking_eval import Store, TestSplitLocked
from ranking_eval.cli import main


@pytest.fixture
def data(tmp_path):
    rng = np.random.default_rng(0)
    queries = pd.DataFrame({"query_id": [str(i) for i in range(80)]})
    queries["slice_half"] = ["x"] * 40 + ["y"] * 40
    qrels = pd.DataFrame(
        [(q, f"p{j}", "ESCI"[j % 4]) for q in queries.query_id for j in range(8)],
        columns=["query_id", "product_id", "label"],
    )
    good = qrels.assign(score=qrels.label.map({"E": 3, "S": 2, "C": 1, "I": 0}))
    noisy = qrels.assign(score=rng.random(len(qrels)))
    queries.to_parquet(tmp_path / "queries.parquet")
    qrels.to_parquet(tmp_path / "qrels.parquet")
    for name, frame in (("good", good), ("noisy", noisy)):
        frame[["query_id", "product_id", "score"]].to_parquet(tmp_path / f"{name}.parquet")
    return tmp_path


def cli(data, *args):
    main(["--store", str(data / "r.sqlite"), "--access-log", str(data / "log.jsonl"), *args])


def evaluate(data, name, *extra):
    run, qrels = str(data / f"{name}.parquet"), str(data / "qrels.parquet")
    identity = ["--protocol", "A", "--system", name, "--variant", "v", "--artifact", "test"]
    cli(data, "evaluate", run, "--qrels", qrels, *identity, *extra)


def test_round_trip_and_comparison(data, capsys):
    cli(data, "load-queries", str(data / "queries.parquet"))
    evaluate(data, "good")
    evaluate(data, "noisy", "--seed", "0")
    evaluate(data, "noisy", "--seed", "1")
    cli(data, "compare", "good/v", "noisy/v", "--name", "g", "--protocol", "A", "--slices")
    cli(data, "report")
    out = capsys.readouterr().out
    assert "1.0000 [1.0000, 1.0000]" in out and "good/v" in out
    store = Store(data / "r.sqlite")
    assert store.seed_matrix("noisy", "v", "dev", "A", "ndcg@10").shape == (2, 80)
    n = store.db.execute("SELECT COUNT(*) FROM comparisons WHERE p_adj IS NOT NULL").fetchone()[0]
    assert n == 2


def test_rerun_supersedes_but_keeps_history(data):
    cli(data, "load-queries", str(data / "queries.parquet"))
    evaluate(data, "good")
    evaluate(data, "good")
    store = Store(data / "r.sqlite")
    assert store.db.execute("SELECT COUNT(*), SUM(active) FROM runs").fetchone() == (2, 1)


def test_test_split_is_locked_and_logged(data):
    with pytest.raises(TestSplitLocked):
        cli(data, "load-queries", str(data / "queries.parquet"), "--split", "test")
    with pytest.raises(TestSplitLocked):
        cli(data, "load-queries", str(data / "queries.parquet"), "--split", "test", "--final")
    assert not (data / "log.jsonl").exists()
    cli(
        data,
        "load-queries",
        str(data / "queries.parquet"),
        "--split",
        "test",
        "--final",
        "--reason",
        "unit test",
    )
    entry = json.loads((data / "log.jsonl").read_text())
    assert entry["reason"] == "unit test" and entry["commit"] and entry["date"]


def test_point_estimate_without_interval_is_refused(tmp_path):
    store = Store(tmp_path / "r.sqlite")
    common = dict(
        system="s",
        variant="v",
        split="dev",
        protocol="A",
        seed=0,
        artifact="x",
        config={},
        git_commit="c",
        job="j",
        per_query={},
    )
    with pytest.raises(TypeError, match="without an interval"):
        store.add_run(metrics={("ndcg@10", "all"): 0.5}, **common)


def test_query_order_cannot_change(tmp_path):
    store = Store(tmp_path / "r.sqlite")
    store.set_queries("dev", ["1", "2"], {})
    with pytest.raises(ValueError, match="differs"):
        store.set_queries("dev", ["2", "1"], {})


def test_rerunning_a_system_removes_comparisons_built_on_the_old_run(data):
    cli(data, "load-queries", str(data / "queries.parquet"))
    evaluate(data, "good")
    evaluate(data, "noisy")
    cli(data, "compare", "good/v", "noisy/v", "--name", "g", "--protocol", "A", "--slices")
    store = Store(data / "r.sqlite")
    count = "SELECT COUNT(*) FROM comparisons"
    assert store.db.execute(count).fetchone()[0] == 3
    assert store.db.execute("SELECT seed_spread FROM comparisons LIMIT 1").fetchone()[0] is None
    evaluate(data, "good")
    assert store.db.execute(count).fetchone()[0] == 0
    cli(data, "compare", "good/v", "noisy/v", "--name", "g", "--protocol", "A")
    evaluate(data, "noisy", "--seed", "1")  # one seed more also makes the comparison stale
    assert store.db.execute(count).fetchone()[0] == 0


def test_seeds_of_one_system_must_share_the_artifact(data):
    cli(data, "load-queries", str(data / "queries.parquet"))
    evaluate(data, "good")
    with pytest.raises(ValueError, match="share one artifact"):
        evaluate(data, "good", "--seed", "1", "--artifact", "other")


def test_commit_is_unknown_without_git(monkeypatch):
    from ranking_eval.testlock import git_commit

    monkeypatch.delenv("RANKING_EVAL_COMMIT", raising=False)
    monkeypatch.setenv("PATH", "/nonexistent")
    assert git_commit() == "unknown"
