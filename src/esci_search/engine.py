"""The search engine that is served. Offline evaluation of served systems runs this same class."""

import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import faiss
import numpy as np
import onnxruntime as ort
import yaml
from pydantic import BaseModel, ConfigDict
from tokenizers import Tokenizer

from .bm25 import BM25
from .fusion import rerank_head, rrf
from .gate import features, probability

QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
CLS, SEP = 101, 102


class EngineConfig(BaseModel):
    """serving.yaml inside an artifact directory."""

    model_config = ConfigDict(extra="forbid")
    system: Literal["bm25", "dense", "bm25_ce", "fused", "fused_ce", "gated"]
    bm25_depth: int = 1000
    dense_depth: int = 200
    ef_search: int = 800
    rrf_k: float = 60.0
    dense_weight: float = 1.0
    rerank_depth: int = 50
    first_weight: float = 0.0  # weight of the first-stage order after reranking (rrf_k applies)
    rerank_max_length: int = 80
    rerank_batch: int = 8
    threads: int = 4
    encoder_precision: str = "int8"  # or fp32: the query is short, so this is affordable


@dataclass
class Result:
    rows: np.ndarray
    scores: np.ndarray
    timings_ms: dict[str, float] = field(default_factory=dict)
    reranked: bool = False
    gate_probability: float | None = None
    first_stage: tuple | None = None  # (lists, rows, scores) before reranking, for gate features


class TokenStore:
    """Product text as word-piece ids, so nothing is tokenised per request."""

    def __init__(self, path: Path) -> None:
        self.tokens = np.load(path / "tokens.npy")
        self.offsets = np.load(path / "token_offsets.npy")

    def __getitem__(self, row: int) -> np.ndarray:
        return self.tokens[self.offsets[row] : self.offsets[row + 1]]


def session(path: Path, threads: int) -> ort.InferenceSession:
    options = ort.SessionOptions()
    options.intra_op_num_threads = threads
    options.inter_op_num_threads = 1
    # Idle worker threads would otherwise spin and be counted as CPU time.
    options.add_session_config_entry("session.intra_op.allow_spinning", "0")
    return ort.InferenceSession(str(path), options, providers=["CPUExecutionProvider"])


def pad(pieces: list[np.ndarray], query_tokens: int | None) -> dict[str, np.ndarray]:
    """Model inputs. `query_tokens` is the length of the first segment for a pair, else None."""
    width = max(len(p) for p in pieces)
    ids = np.zeros((len(pieces), width), dtype=np.int64)
    mask, types = np.zeros_like(ids), np.zeros_like(ids)
    for i, piece in enumerate(pieces):
        ids[i, : len(piece)] = piece
        mask[i, : len(piece)] = 1
        if query_tokens is not None:
            types[i, query_tokens : len(piece)] = 1
    return {"input_ids": ids, "attention_mask": mask, "token_type_ids": types}


class Engine:
    def __init__(self, path: Path, **overrides) -> None:
        settings = yaml.safe_load((path / "serving.yaml").read_text())
        self.config = c = EngineConfig.model_validate({**settings, **overrides})
        self.ids = np.load(path / "product_ids.npy")
        self.uses_bm25 = c.system != "dense"
        self.uses_dense = c.system in ("dense", "fused", "fused_ce", "gated")
        self.uses_ce = c.system in ("bm25_ce", "fused_ce", "gated")
        if self.uses_bm25:
            self.bm25 = BM25.load(path / "bm25", mmap=False)
        if self.uses_dense:
            self.index = faiss.read_index(str(path / "dense.faiss"))
            self.index.hnsw.efSearch = max(c.ef_search, c.dense_depth)
            self.encoder = session(
                path / "encoder" / f"model.{c.encoder_precision}.onnx", c.threads
            )
            self.encoder_tok = Tokenizer.from_file(str(path / "encoder" / "tokenizer.json"))
            self.encoder_tok.no_padding()
            self.encoder_tok.enable_truncation(64)
        if self.uses_ce:
            self.reranker = session(path / "reranker" / "model.int8.onnx", c.threads)
            self.rerank_tok = Tokenizer.from_file(str(path / "reranker" / "tokenizer.json"))
            self.rerank_tok.no_padding()
            self.rerank_tok.no_truncation()
            self.texts = TokenStore(path / "texts")
        self.gate = json.loads((path / "gate.json").read_text()) if c.system == "gated" else None

    def embed_query(self, query: str) -> np.ndarray:
        ids = np.array([self.encoder_tok.encode(QUERY_PREFIX + query).ids], dtype=np.int64)
        feed = {
            "input_ids": ids,
            "attention_mask": np.ones_like(ids),
            "token_type_ids": np.zeros_like(ids),
        }
        return self.encoder.run(None, feed)[0].astype(np.float32)

    def rerank_scores(self, query: str, rows: np.ndarray) -> np.ndarray:
        c = self.config
        q = self.rerank_tok.encode(query, add_special_tokens=False).ids[: c.rerank_max_length // 2]
        head = np.array([CLS, *q, SEP], dtype=np.int64)
        room = c.rerank_max_length - len(head) - 1
        pieces = [np.concatenate([head, self.texts[r][:room], [SEP]]) for r in rows]
        out = np.empty(len(rows), dtype=np.float32)
        # Similar lengths go together, so little time is spent on padding.
        by_length = np.argsort([len(p) for p in pieces], kind="stable")
        for start in range(0, len(rows), c.rerank_batch):
            part = by_length[start : start + c.rerank_batch]
            out[part] = self.reranker.run(None, pad([pieces[i] for i in part], len(head)))[0]
        return out

    def search(self, query: str, keep: int = 200) -> Result:
        c, timings, start = self.config, {}, time.perf_counter()

        def lap(name: str) -> None:
            nonlocal mark
            now = time.perf_counter()
            timings[name] = (now - mark) * 1000
            mark = now

        mark = start
        lists: dict[str, tuple[np.ndarray, np.ndarray]] = {}
        if self.uses_bm25:
            lists["bm25"] = self.bm25.search(query, c.bm25_depth)
            lap("bm25")
        if self.uses_dense:
            vector = self.embed_query(query)
            lap("encode")
            scores, found = self.index.search(vector, c.dense_depth)
            rows, scores = found[0][found[0] >= 0], scores[0][found[0] >= 0]
            best = np.lexsort((rows, -scores))  # equal scores in product id order, as evaluated
            lists["dense"] = (rows[best], scores[best])
            lap("ann")
        if len(lists) == 2:
            parts = [lists["bm25"][0], lists["dense"][0]]
            rows, scores = rrf(parts, [1.0, c.dense_weight], c.rrf_k)
            lap("fuse")
        else:
            rows, scores = next(iter(lists.values()))
        result = Result(rows[:keep], scores[:keep])
        result.first_stage = (lists, result.rows, result.scores)
        if self.uses_ce and len(result.rows):
            if self.gate is not None:
                result.gate_probability = probability(
                    self.gate, features(query, lists, result.rows, result.scores)
                )
                lap("gate")
            if self.gate is None or result.gate_probability >= self.gate["threshold"]:
                head = self.rerank_scores(query, result.rows[: c.rerank_depth])
                result.rows, result.scores = rerank_head(result.rows, head, c.first_weight, c.rrf_k)
                result.reranked = True
                lap("rerank")
        timings["total"] = (time.perf_counter() - start) * 1000
        result.timings_ms = timings
        return result

    def rank_pool(self, query: str, rows: np.ndarray, reranked: bool = True) -> np.ndarray:
        """Protocol A: score a given set of products the way this system would order them."""
        if not (self.uses_ce and reranked):
            return self.first_stage_pool(query, rows)
        scores, c = self.rerank_scores(query, rows), self.config
        if c.first_weight == 0:
            return scores
        order = np.lexsort((rows, -self.first_stage_pool(query, rows)))
        mixed_rows, mixed = rerank_head(rows[order], scores[order], c.first_weight, c.rrf_k)
        table = dict(zip(mixed_rows.tolist(), mixed.tolist(), strict=True))
        return np.array([table[r] for r in rows.tolist()])

    def first_stage_pool(self, query: str, rows: np.ndarray) -> np.ndarray:
        by_list = []
        if self.uses_bm25:
            by_list.append(self.bm25.scores(query)[rows])
        if self.uses_dense:
            storage = faiss.downcast_index(self.index.storage)
            vectors = np.stack([storage.reconstruct(int(r)) for r in rows])
            by_list.append(vectors @ self.embed_query(query)[0])
        if len(by_list) == 1:
            return by_list[0]
        # As in search(), a product with no query word gets nothing from the BM25 list.
        sparse, dense = by_list
        ordered = [rows[np.lexsort((rows, -sparse))][: int((sparse > 0).sum())]]
        ordered.append(rows[np.lexsort((rows, -dense))])
        fused, scores = rrf(ordered, [1.0, self.config.dense_weight], self.config.rrf_k)
        table = dict(zip(fused.tolist(), scores.tolist(), strict=True))
        return np.array([table[r] for r in rows.tolist()])
