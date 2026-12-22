"""A tiny synthetic catalogue and a complete serving directory with small random models."""

import json

import numpy as np
import pandas as pd
import pytest

WORDS = ["red", "blue", "shoe", "lamp", "nike", "running", "desk", "kitchen", "women", "size"]


@pytest.fixture(scope="session")
def catalogue() -> pd.DataFrame:
    rng = np.random.default_rng(0)
    titles = [" ".join(rng.choice(WORDS, 4, replace=False)) for _ in range(300)]
    return pd.DataFrame(
        {
            "product_id": [f"P{i:09d}" for i in range(300)],
            "title": titles,
            "brand": None,
            "bullet_point": None,
        }
    )


@pytest.fixture(scope="session")
def artifact(tmp_path_factory, catalogue):
    torch = pytest.importorskip("torch")
    import faiss
    import yaml
    from tokenizers import Tokenizer, models, normalizers, pre_tokenizers, processors
    from transformers import BertConfig, BertForSequenceClassification, BertModel

    from esci_search.bm25 import BM25, tokenize
    from esci_search.build_artifact import token_store
    from esci_search.export_onnx import export
    from esci_search.index import build

    root = tmp_path_factory.mktemp("artifact")
    vocab = {"[PAD]": 0, "[UNK]": 100, "[CLS]": 101, "[SEP]": 102}
    vocab |= {w: 1000 + i for i, w in enumerate(WORDS)}
    tok = Tokenizer(models.WordPiece(vocab, unk_token="[UNK]"))
    tok.normalizer = normalizers.BertNormalizer()
    tok.pre_tokenizer = pre_tokenizers.BertPreTokenizer()
    tok.post_processor = processors.TemplateProcessing(
        single="[CLS] $A [SEP]",
        pair="[CLS] $A [SEP] $B:1 [SEP]:1",
        special_tokens=[("[CLS]", 101), ("[SEP]", 102)],
    )
    torch.manual_seed(0)
    config = BertConfig(
        vocab_size=30522,
        hidden_size=32,
        num_hidden_layers=2,
        num_attention_heads=2,
        intermediate_size=64,
        num_labels=1,
    )
    for name, kind, model in (
        ("encoder", "bi", BertModel(config)),
        ("reranker", "cross", BertForSequenceClassification(config)),
    ):
        source = root / f"src_{name}"
        model.save_pretrained(source)
        tok.save(str(source / "tokenizer.json"))
        export(source, root / name, kind)
    texts = list(catalogue["title"])
    BM25.build(tokenize(texts, ids=True), 1.2, 0.5).save(root / "bm25")
    docs = np.random.default_rng(1).normal(size=(300, 32)).astype(np.float32)
    docs /= np.linalg.norm(docs, axis=1, keepdims=True)
    faiss.write_index(build(docs, 16, 100), str(root / "dense.faiss"))
    token_store(texts, root / "reranker" / "tokenizer.json", 80, root / "texts")
    np.save(root / "product_ids.npy", catalogue["product_id"].to_numpy().astype("S"))
    raw = [t.encode() for t in texts]
    np.save(root / "titles.npy", np.frombuffer(b"".join(raw), dtype=np.uint8))
    np.save(root / "title_offsets.npy", np.cumsum([0, *map(len, raw)]))
    (root / "serving.yaml").write_text(
        yaml.safe_dump({"system": "fused_ce", "rerank_depth": 10, "dense_depth": 50, "threads": 1})
    )
    (root / "gate.json").write_text(json.dumps({}))
    return root
