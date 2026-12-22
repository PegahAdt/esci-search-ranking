import numpy as np
import pandas as pd
import pytest

from esci_search.bm25 import BM25, tokenize, top_k
from esci_search.fusion import rerank_head, rrf
from esci_search.paths import DATA
from esci_search.slices import catalogue_statistics, label
from esci_search.text import normalise_query, product_texts


def test_rrf_by_hand():
    rows, scores = rrf([np.array([7, 3]), np.array([3, 9])], [1.0, 1.0], k=60)
    assert rows.tolist() == [3, 7, 9]
    assert scores[0] == pytest.approx(1 / 62 + 1 / 61)
    assert scores[1] == pytest.approx(1 / 61)


def test_rerank_head_keeps_the_tail_in_place():
    rows, scores = rerank_head(np.array([5, 6, 7, 8]), np.array([0.1, 0.9]))
    assert rows.tolist() == [6, 5, 7, 8]
    assert (np.diff(scores) < 0).all()


def test_rerank_head_can_keep_some_of_the_first_order():
    # New order: 7, 6, 5. By hand with k = 1 and weight 1, row 5: 1/4 + 1/2, row 6: 1/3 + 1/3,
    # row 7: 1/2 + 1/4. Rows 5 and 7 tie and the lower row wins.
    rows, scores = rerank_head(np.array([5, 6, 7, 8]), np.array([0.1, 0.2, 0.9]), 1.0, k=1.0)
    assert rows.tolist() == [5, 7, 6, 8]
    assert scores[:3] == pytest.approx([0.75, 0.75, 2 / 3]) and scores[3] < scores[2]


def test_top_k_drops_zero_scores_and_breaks_ties_by_row():
    assert top_k(np.array([0.0, 2.0, 2.0, 3.0]), 10).tolist() == [3, 1, 2]


def test_bm25_finds_the_right_document_and_survives_unknown_words():
    index = BM25.build(tokenize(["red shoes size 8", "blue lamp", "red lamp"], ids=True), 1.2, 0.5)
    assert index.search("shoe size 8", 3)[0].tolist() == [0]
    assert len(index.search("zzzz", 3)[0]) == 0
    assert len(index.search("the", 3)[0]) == 0


def test_product_text_is_clean():
    frame = pd.DataFrame({"title": ["A  <b>B</b>"], "brand": [None], "bullet_point": ["x\ny"]})
    assert product_texts(frame, "title_brand_bullets") == ["A B x y"]


def test_ordinary_words_are_not_brands():
    catalogue = pd.DataFrame(
        {
            "title": ["nike shoe"] * 6 + ["black shoe"] * 20,
            "brand": ["Nike"] * 6 + ["Black"] * 5 + [None] * 15,
            "bullet_point": [None] * 26,
        }
    )
    stats = catalogue_statistics(catalogue, {"nike", "black", "shoe"})
    assert stats["brands"] == ["nike"]
    queries = pd.DataFrame(
        {"query": ["nike shoe", "black shoe"], "n_judged": [3, 9], "source": "x"}
    )
    out, _ = label(queries, stats, None)
    assert out["slice_brand"].tolist() == ["brand", "generic"]


@pytest.mark.skipif(not (DATA / "train_queries.parquet").exists(), reason="needs exported data")
def test_no_query_leaks_between_exported_splits():
    raw = DATA / "raw" / "shopping_queries_dataset_examples.parquet"
    columns = ["query_id", "query", "product_locale", "small_version", "split"]
    examples = pd.read_parquet(raw, columns=columns)
    us = examples[(examples.product_locale == "us") & (examples.small_version == 1)]
    test = us[us.split == "test"].drop_duplicates("query_id")
    frames = {"test": test.assign(query_id=test.query_id.astype(str))}
    for split in ("train", "dev", "policy"):
        frames[split] = pd.read_parquet(DATA / f"{split}_queries.parquet")
    ids = {s: set(f["query_id"]) for s, f in frames.items()}
    texts = {s: set(f["query"].map(normalise_query)) for s, f in frames.items()}
    for a in frames:
        for b in frames:
            if a < b:
                assert not ids[a] & ids[b], (a, b)
                assert not texts[a] & texts[b], (a, b)
