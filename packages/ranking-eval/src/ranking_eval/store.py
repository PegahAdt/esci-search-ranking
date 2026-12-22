"""SQLite results store. A quality metric cannot be stored without its interval."""

import datetime as dt
import json
import sqlite3
import uuid
import warnings
import zlib
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

from .stats import Comparison, Floats, Interval, benjamini_hochberg

SCHEMA = """
CREATE TABLE IF NOT EXISTS query_sets (
  split TEXT PRIMARY KEY, query_ids TEXT NOT NULL, slices TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS runs (
  run_id TEXT PRIMARY KEY, system TEXT NOT NULL, variant TEXT NOT NULL, split TEXT NOT NULL,
  protocol TEXT NOT NULL CHECK (protocol IN ('A','B')), seed INTEGER NOT NULL,
  artifact TEXT NOT NULL, config TEXT NOT NULL, git_commit TEXT NOT NULL, job TEXT NOT NULL,
  created TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS metrics (
  run_id TEXT NOT NULL REFERENCES runs, metric TEXT NOT NULL, slice TEXT NOT NULL,
  value REAL NOT NULL, lo REAL NOT NULL, hi REAL NOT NULL, n INTEGER NOT NULL,
  PRIMARY KEY (run_id, metric, slice), CHECK (lo <= hi));
CREATE TABLE IF NOT EXISTS per_query (
  run_id TEXT NOT NULL REFERENCES runs, metric TEXT NOT NULL, data BLOB NOT NULL,
  PRIMARY KEY (run_id, metric));
CREATE TABLE IF NOT EXISTS comparisons (
  name TEXT NOT NULL, split TEXT NOT NULL, protocol TEXT NOT NULL, metric TEXT NOT NULL,
  slice TEXT NOT NULL, a TEXT NOT NULL, b TEXT NOT NULL, kind TEXT NOT NULL,
  delta REAL NOT NULL, lo REAL NOT NULL, hi REAL NOT NULL, p REAL NOT NULL, p_adj REAL,
  n_tests INTEGER, seed_spread REAL, n INTEGER NOT NULL, git_commit TEXT NOT NULL,
  created TEXT NOT NULL, run_ids TEXT NOT NULL,
  PRIMARY KEY (name, split, protocol, metric, slice));
CREATE TABLE IF NOT EXISTS facts (
  topic TEXT NOT NULL, name TEXT NOT NULL, value REAL NOT NULL, unit TEXT NOT NULL,
  context TEXT NOT NULL, git_commit TEXT NOT NULL, created TEXT NOT NULL,
  PRIMARY KEY (topic, name));
"""
# Created with the first run that has a hash, so that reading an older store does not change it.
JUDGMENTS = """
CREATE TABLE IF NOT EXISTS run_judgments (
  run_id TEXT PRIMARY KEY REFERENCES runs, qrels_hash TEXT NOT NULL)
"""


def now() -> str:
    return dt.datetime.now(dt.UTC).isoformat(timespec="seconds")


class Store:
    def __init__(self, path: Path | str) -> None:
        self.db = sqlite3.connect(path, timeout=120)
        self.db.executescript(SCHEMA)

    def close(self) -> None:
        self.db.close()

    # Query sets: per-query vectors of a split all share this order.
    def set_queries(
        self, split: str, query_ids: Sequence[str], slices: Mapping[str, Sequence[str]]
    ) -> None:
        if len(set(query_ids)) != len(query_ids):
            raise ValueError("a query id appears twice")
        for name, groups in slices.items():
            if len(groups) != len(query_ids):
                raise ValueError(f"slice {name} needs one group per query")
        ids, groups_of = json.dumps(list(query_ids)), {k: list(v) for k, v in slices.items()}
        packed = json.dumps(groups_of)
        old = self.db.execute(
            "SELECT query_ids, slices FROM query_sets WHERE split=?", (split,)
        ).fetchone()
        if old and old[0] != ids:
            raise ValueError(f"query set for {split} differs from the one already stored")
        scored = self.db.execute("SELECT 1 FROM runs WHERE split=? LIMIT 1", (split,)).fetchone()
        if old and scored and json.loads(old[1]) != groups_of:
            raise ValueError(f"slices of {split} cannot change after a run was scored with them")
        with self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO query_sets VALUES (?,?,?)", (split, ids, packed)
            )

    def queries(self, split: str) -> tuple[list[str], dict[str, list[str]]]:
        row = self.db.execute(
            "SELECT query_ids, slices FROM query_sets WHERE split=?", (split,)
        ).fetchone()
        if row is None:
            raise KeyError(f"no query set stored for {split}")
        return json.loads(row[0]), json.loads(row[1])

    def add_run(
        self,
        *,
        system: str,
        variant: str,
        split: str,
        protocol: str,
        seed: int,
        artifact: str,
        config: Mapping[str, Any],
        git_commit: str,
        job: str,
        metrics: Mapping[tuple[str, str], Interval],
        per_query: Mapping[str, Floats],
        qrels_hash: str | None = None,
    ) -> str:
        """Store a run. An earlier run with the same identity is kept but marked inactive."""
        if not metrics:
            raise ValueError("a run needs metrics")
        for key, value in metrics.items():
            if not isinstance(value, Interval):
                raise TypeError(f"{key}: point estimate without an interval refused")
        other_seeds = self.db.execute(
            "SELECT DISTINCT artifact FROM runs WHERE system=? AND variant=? AND split=?"
            " AND protocol=? AND seed<>? AND active=1",
            (system, variant, split, protocol, seed),
        ).fetchall()
        if any(row[0] != artifact for row in other_seeds):
            raise ValueError(f"{system}/{variant}: seeds must share one artifact, got {artifact!r}")
        run_id = uuid.uuid4().hex[:12]
        with self.db:
            # Any new run changes what this system's comparisons would say: a replaced seed, or
            # one seed more. They are removed and must be computed again.
            name = f"{system}/{variant}"
            self.db.execute(
                "DELETE FROM comparisons WHERE split=? AND protocol=? AND (a=? OR b=?)",
                (split, protocol, name, name),
            )
            self.db.execute(
                "UPDATE runs SET active=0 WHERE system=? AND variant=? AND split=? AND protocol=?"
                " AND seed=?",
                (system, variant, split, protocol, seed),
            )
            self.db.execute(
                "INSERT INTO runs VALUES (?,?,?,?,?,?,?,?,?,?,?,1)",
                (run_id, system, variant, split, protocol, seed, artifact)
                + (json.dumps(config, sort_keys=True), git_commit, job, now()),
            )
            self.db.executemany(
                "INSERT INTO metrics VALUES (?,?,?,?,?,?,?)",
                [(run_id, m, s, i.value, i.lo, i.hi, i.n) for (m, s), i in metrics.items()],
            )
            self.db.executemany(
                "INSERT INTO per_query VALUES (?,?,?)",
                [
                    (run_id, m, zlib.compress(np.asarray(v, dtype=np.float32).tobytes(), 6))
                    for m, v in per_query.items()
                ],
            )
            if qrels_hash is not None:
                self.db.execute(JUDGMENTS)
                self.db.execute("INSERT INTO run_judgments VALUES (?,?)", (run_id, qrels_hash))
        self.adjust_slices(split)
        return run_id

    def check_same_judgments(self, run_ids: Sequence[str]) -> None:
        """Refuse runs scored on different labels. Runs stored before hashes existed only warn."""
        exists = "SELECT 1 FROM sqlite_master WHERE type='table' AND name='run_judgments'"
        known: dict[str, str] = {}
        if self.db.execute(exists).fetchone():
            marks = ",".join("?" * len(run_ids))
            known = dict(
                self.db.execute(
                    f"SELECT run_id, qrels_hash FROM run_judgments WHERE run_id IN ({marks})",
                    list(run_ids),
                ).fetchall()
            )
        if len(set(known.values())) > 1:
            raise ValueError("these runs were scored on different judgments")
        unknown = len(set(run_ids) - set(known))
        if unknown:
            warnings.warn(f"{unknown} runs have no record of their judgments", stacklevel=3)

    def run_ids(self, system: str, variant: str, split: str, protocol: str) -> list[str]:
        """Active runs of one system, one per seed."""
        rows = self.db.execute(
            "SELECT run_id FROM runs WHERE system=? AND variant=? AND split=? AND protocol=?"
            " AND active=1 ORDER BY seed",
            (system, variant, split, protocol),
        ).fetchall()
        if not rows:
            raise KeyError(f"no active run: {system}/{variant} {split} {protocol}")
        return [r[0] for r in rows]

    def per_query(self, run_id: str, metric: str) -> Floats:
        row = self.db.execute(
            "SELECT data FROM per_query WHERE run_id=? AND metric=?", (run_id, metric)
        ).fetchone()
        if row is None:
            raise KeyError(f"no per-query {metric} for {run_id}")
        return np.frombuffer(zlib.decompress(row[0]), dtype=np.float32).astype(np.float64)

    def seed_matrix(
        self, system: str, variant: str, split: str, protocol: str, metric: str
    ) -> Floats:
        """Seeds x queries."""
        ids = self.run_ids(system, variant, split, protocol)
        return np.stack([self.per_query(i, metric) for i in ids])

    def add_comparison(
        self,
        *,
        name: str,
        split: str,
        protocol: str,
        metric: str,
        slice_: str,
        a: str,
        b: str,
        kind: str,
        result: Comparison,
        run_ids: Sequence[str],
        git_commit: str,
        seed_spread: float | None = None,
    ) -> None:
        if kind not in ("primary", "exploratory"):
            raise ValueError("kind must be primary or exploratory")
        r = result
        with self.db:
            self.db.execute(
                f"INSERT OR REPLACE INTO comparisons VALUES ({','.join('?' * 19)})",
                (name, split, protocol, metric, slice_, a, b, kind, r.delta, r.lo, r.hi, r.p)
                + (None, None, seed_spread, r.n, git_commit, now(), ",".join(run_ids)),
            )

    def adjust_slices(self, split: str) -> None:
        """Benjamini-Hochberg over one family: every slice test stored for this split."""
        rows = self.db.execute(
            "SELECT rowid, p FROM comparisons WHERE split=? AND slice<>'all'", (split,)
        ).fetchall()
        adjusted = benjamini_hochberg([p for _, p in rows])
        with self.db:
            self.db.executemany(
                "UPDATE comparisons SET p_adj=?, n_tests=? WHERE rowid=?",
                [(q, len(rows), rowid) for (rowid, _), q in zip(rows, adjusted, strict=True)],
            )

    def add_fact(
        self, topic: str, name: str, value: float, unit: str, context: str, git_commit: str
    ) -> None:
        """Counts, latencies and costs: measured values that are not per-query quality."""
        self.add_facts(topic, {name: (value, unit, context)}, git_commit)

    def add_facts(
        self,
        topic: str,
        facts: Mapping[str, tuple[float, str, str]],
        git_commit: str,
        *,
        replace_topic: bool = False,
    ) -> None:
        """Many facts, name to (value, unit, context), in one transaction: all or none."""
        with self.db:
            if replace_topic:
                self.db.execute("DELETE FROM facts WHERE topic=?", (topic,))
            self.db.executemany(
                "INSERT OR REPLACE INTO facts VALUES (?,?,?,?,?,?,?)",
                [
                    (topic, name, float(value), unit, context, git_commit, now())
                    for name, (value, unit, context) in facts.items()
                ],
            )

    def facts(self, topic: str) -> dict[str, float]:
        rows = self.db.execute("SELECT name, value FROM facts WHERE topic=?", (topic,))
        return {str(k): float(v) for k, v in rows}
