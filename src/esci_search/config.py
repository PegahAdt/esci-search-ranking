"""One YAML per experiment, validated. An unknown key is an error."""

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict

from .paths import MODELS, RUNS


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class BiConfig(Strict):
    name: str
    base: str = "bge-base-en-v1.5"
    negatives: Literal["in_batch", "bm25", "self"] = "bm25"
    substitute: Literal["weak_positive", "excluded", "negative"] = "excluded"
    dense_run: str | None = None  # whose top 200 the self-mined negatives come from
    fields: str = "title_brand_bullets"
    max_length: int = 128
    positives_per_query: int = 4
    hard_negatives: int = 4
    unjudged_share: float = 0.5  # at most this share of a query's hard-negative slots
    unjudged_ranks: tuple[int, int] = (50, 200)
    weak_weight: float = 0.1  # the official Substitute gain
    temperature: float = 0.02
    batch_size: int = 128
    epochs: int = 3
    lr: float = 2e-5


class CrossConfig(Strict):
    name: str
    base: str = "ms-marco-electra-base"
    layers: list[int] | None = None  # which layers of `base` the student keeps
    teacher: str | None = None  # model whose logits are matched
    losses: list[Literal["labels", "logits", "ranking"]] = ["labels"]
    fields: str = "title_brand"
    max_length: int = 80
    queries_per_batch: int = 16
    products_per_query: int = 16
    epochs: int = 2
    # Unlabelled products from a first-stage run on train, scored by the teacher. The label loss
    # skips them. This shows the student what it will see in production.
    candidates: str | None = None
    candidate_depth: int = 50
    candidates_per_query: int = 16
    lr: float = 2e-5


def load[T: Strict](kind: type[T], path: Path) -> T:
    return kind.model_validate(yaml.safe_load(path.read_text()))


def model_path(name: str) -> Path:
    """A downloaded checkpoint, or a model trained here."""
    return MODELS / name if (MODELS / name).exists() else RUNS / name
