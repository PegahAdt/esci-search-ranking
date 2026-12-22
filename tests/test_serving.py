import numpy as np
import pandas as pd
import pytest

pytest.importorskip("torch")
from fastapi.testclient import TestClient  # noqa: E402
from tokenizers import Tokenizer  # noqa: E402

from esci_search.compose import rerank  # noqa: E402
from esci_search.engine import Engine, pad, session  # noqa: E402
from esci_search.serving.app import RateLimiter, app  # noqa: E402


@pytest.fixture
def client(artifact, monkeypatch):
    monkeypatch.setenv("ESCI_ARTIFACT", str(artifact))
    monkeypatch.setenv("ESCI_THREADS", "1")
    monkeypatch.setenv("ESCI_RATE_PER_MINUTE", "5")
    with TestClient(app) as c:
        yield c


def test_search_returns_ranked_products_and_timings(client):
    body = client.get("/search", params={"q": "red shoe", "k": 5}).json()
    assert [r["rank"] for r in body["results"]] == [1, 2, 3, 4, 5]
    scores = [r["score"] for r in body["results"]]
    assert scores == sorted(scores, reverse=True)
    assert body["reranked"] and body["results"][0]["title"]
    stages = {"bm25", "encode", "ann", "fuse", "rerank", "total"}
    assert set(body["timings_ms"]) == stages
    assert (
        sum(v for k, v in body["timings_ms"].items() if k != "total")
        <= body["timings_ms"]["total"] + 0.01
    )


def test_limits_health_and_metrics(client):
    assert client.get("/search", params={"q": "x" * 201}).status_code == 422
    assert client.get("/search", params={"q": "   "}).status_code == 422
    codes = [client.get("/search", params={"q": "lamp"}).status_code for _ in range(7)]
    assert codes[0] == 200 and codes[-1] == 429
    assert client.get("/healthz").json()["products"] == 300
    assert "search_stage_ms_bucket" in client.get("/metrics").text


def test_rate_limiter_refills():
    limiter = RateLimiter(2)
    assert [limiter.allow("a", 0.0) for _ in range(3)] == [True, True, False]
    assert limiter.allow("b", 0.0)
    assert limiter.allow("a", 31.0) and not limiter.allow("a", 31.0)


def test_stored_tokens_equal_a_fresh_pair_encoding(artifact, catalogue):
    """The engine joins stored product tokens to the query; that must equal the usual tokenizer."""
    engine = Engine(artifact)
    tok = Tokenizer.from_file(str(artifact / "reranker" / "tokenizer.json"))
    tok.enable_truncation(80, strategy="only_second")
    rows = np.array([3, 14, 159, 265])
    query = "blue running shoe"
    model = session(artifact / "reranker" / "model.int8.onnx", 1)
    for row, score in zip(rows, engine.rerank_scores(query, rows), strict=True):
        enc = tok.encode(query, catalogue["title"][int(row)])
        feed = pad([np.array(enc.ids)], enc.type_ids.count(0))
        assert feed["token_type_ids"][0].tolist() == enc.type_ids
        # Dynamic quantisation picks its input range per batch, so scores move slightly with it.
        assert model.run(None, feed)[0][0] == pytest.approx(score, abs=0.05)


def test_protocol_a_scores_every_judged_product(artifact):
    rows = np.arange(20)
    for system in ("bm25", "dense", "fused", "fused_ce", "bm25_ce"):
        assert len(Engine(artifact, system=system).rank_pool("red lamp", rows)) == 20


def test_query_with_no_known_word(artifact):
    assert len(Engine(artifact, system="bm25_ce").search("zzz").rows) == 0
    assert len(Engine(artifact).search("zzz").rows) > 0


def test_search_order_follows_the_reranker_and_uses_the_whole_query(artifact):
    """Ties the rows returned by search() to scores computed separately."""
    engine = Engine(artifact)
    for query in ("red shoe", "blue kitchen lamp"):
        found = engine.search(query)
        head = found.rows[: engine.config.rerank_depth]
        again = engine.rerank_scores(query, head)
        assert (np.diff(again) < 0.05).all()  # best first, up to the per-batch INT8 wobble
    lexical = Engine(artifact, system="bm25")
    want = lexical.bm25.scores("blue kitchen lamp")
    rows = lexical.search("blue kitchen lamp").rows
    assert want[rows[0]] == want.max() and (np.diff(want[rows]) <= 0).all()


@pytest.mark.parametrize("weight", [0.0, 0.25, 1.0])
def test_serving_and_offline_reranking_agree_exactly(artifact, weight):
    """Systems 6 and 7 come from the engine, system 5 from compose.rerank. Same rule, same order."""
    engine = Engine(artifact, system="fused_ce", first_weight=weight, rrf_k=20, rerank_depth=20)
    first = Engine(artifact, system="fused", rrf_k=20)
    ids = np.array([i.decode() for i in engine.ids])
    position = pd.Series(np.arange(len(ids)), index=ids)

    def frame(rows, scores):
        return pd.DataFrame({"query_id": "1", "product_id": ids[rows], "score": scores})

    def order(run):  # as the harness ranks: score, then product id
        return list(run.sort_values(["score", "product_id"], ascending=[False, True])["product_id"])

    for query in ("red shoe", "blue kitchen lamp"):
        found = first.search(query)
        scored = frame(found.rows[:20], engine.rerank_scores(query, found.rows[:20]))
        offline = rerank(frame(found.rows, found.scores), scored, position, 20, 200, weight, 20)
        assert order(offline) == list(ids[engine.search(query).rows])
        pool = np.arange(5, 45)
        start = frame(pool, first.rank_pool(query, pool))
        scored = frame(pool, engine.rerank_scores(query, pool))
        offline = rerank(start, scored, position, None, None, weight, 20)
        assert order(offline) == order(frame(pool, engine.rank_pool(query, pool)))


def test_a_misspelled_system_stops_the_server(artifact, monkeypatch):
    monkeypatch.setenv("ESCI_ARTIFACT", str(artifact))
    monkeypatch.setenv("ESCI_SYSTEM", "fused-ce")
    with pytest.raises(ValueError, match="fused_ce"), TestClient(app):
        pass


def test_the_artifact_sets_the_threads_unless_overridden(artifact, monkeypatch):
    monkeypatch.setenv("ESCI_ARTIFACT", str(artifact))
    monkeypatch.delenv("ESCI_THREADS", raising=False)
    with TestClient(app) as c:
        assert c.app.state.engine.config.threads == 1
