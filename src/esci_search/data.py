"""Read the exported tables. The test split stays behind the harness lock."""

import numpy as np
import pandas as pd
from ranking_eval import guard

from .paths import DATA, REPO


def load_split(
    split: str, final: bool = False, reason: str = ""
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Queries and judgments of one split."""
    guard(split, final=final, reason=reason, log=REPO / "results" / "test_access.jsonl")
    queries = pd.read_parquet(DATA / f"{split}_queries.parquet")
    return queries, pd.read_parquet(DATA / f"{split}_qrels.parquet")


def load_queries(split: str, final: bool = False, reason: str = "") -> pd.DataFrame:
    """Queries of one split, without reading its judgments."""
    guard(split, final=final, reason=reason, log=REPO / "results" / "test_access.jsonl")
    return pd.read_parquet(DATA / f"{split}_queries.parquet")


def load_catalogue(columns: list[str] | None = None) -> pd.DataFrame:
    return pd.read_parquet(DATA / "catalogue.parquet", columns=columns)


def judged_rows(qrels: pd.DataFrame, product_ids: pd.Series) -> dict[str, np.ndarray]:
    """Catalogue row numbers of the judged products, per query."""
    position = pd.Series(np.arange(len(product_ids)), index=product_ids)
    rows = position.loc[qrels["product_id"]].to_numpy()
    return {str(q): rows[idx] for q, idx in qrels.groupby("query_id").indices.items()}


def to_run(
    rows: dict[str, np.ndarray], scores: dict[str, np.ndarray], product_ids: pd.Series
) -> pd.DataFrame:
    """Flat ranking file: one line per query and product."""
    ids = product_ids.to_numpy()
    return pd.DataFrame(
        {
            "query_id": np.repeat(list(rows), [len(r) for r in rows.values()]),
            "product_id": ids[np.concatenate(list(rows.values()))],
            "score": np.concatenate([scores[q] for q in rows]).astype(np.float64),
        }
    )
