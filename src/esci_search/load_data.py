"""Load ESCI into PostgreSQL, build splits, run the checks, export Parquet for the other jobs."""

import argparse
import os

import pandas as pd
import psycopg
import pyarrow.parquet as pq
from ranking_eval import Store, git_commit, guard

from .paths import DATA, REPO, RESULTS

RAW = DATA / "raw"
PRODUCTS = ["product_locale", "product_id", "product_title", "product_description"]
PRODUCTS += ["product_bullet_point", "product_brand", "product_color"]
EXAMPLES = ["example_id", "query", "query_id", "product_id", "product_locale", "esci_label"]
EXAMPLES += ["small_version", "large_version", "split"]


def sql(name: str) -> str:
    return (REPO / "sql" / name).read_text()


def copy_parquet(cur: psycopg.Cursor, path: str, table: str, columns: list[str]) -> None:
    with cur.copy(f"COPY esci.{table} FROM STDIN") as copy:
        for batch in pq.ParquetFile(RAW / path).iter_batches(50_000, columns=columns):
            for row in zip(*(batch[c].to_pylist() for c in columns), strict=True):
                # PostgreSQL text cannot hold NUL bytes.
                copy.write_row([v.replace("\0", " ") if isinstance(v, str) else v for v in row])


def frame(con: psycopg.Connection, query: str, params: tuple = ()) -> pd.DataFrame:
    cur = con.execute(query, params)
    return pd.DataFrame(cur.fetchall(), columns=[d.name for d in cur.description or []])


def export_split(con: psycopg.Connection, split: str) -> None:
    q = """SELECT query_id::text AS query_id, query, source, n_judged FROM esci.queries
           JOIN esci.split_assignment s USING (query_id) WHERE s.split = %s ORDER BY queries.query_id"""
    j = """SELECT j.query_id::text AS query_id, product_id, label::text AS label FROM esci.judgments j
           JOIN esci.split_assignment s USING (query_id) WHERE s.split = %s ORDER BY 1, 2"""
    frame(con, q, (split,)).to_parquet(DATA / f"{split}_queries.parquet")
    frame(con, j, (split,)).to_parquet(DATA / f"{split}_qrels.parquet")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export-test", action="store_true", help="only export test (Phase 7)")
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--reason", default="")
    args = parser.parse_args()
    with psycopg.connect(os.environ["ESCI_DSN"], autocommit=True) as con:
        if args.export_test:
            log = REPO / "results" / "test_access.jsonl"
            guard("test", final=args.final, reason=args.reason, log=log)
            export_split(con, "test")
            return
        cur = con.cursor()
        cur.execute(sql("01_schema.sql"))
        copy_parquet(
            cur,
            "shopping_queries_dataset_products.parquet",
            "products (product_locale, product_id, title, description, bullet_point, brand, color)",
            PRODUCTS,
        )
        copy_parquet(cur, "shopping_queries_dataset_examples.parquet", "examples", EXAMPLES)
        sources = pd.read_csv(RAW / "shopping_queries_dataset_sources.csv")
        with cur.copy("COPY esci.sources FROM STDIN") as copy:
            for row in sources[["query_id", "source"]].itertuples(index=False):
                copy.write_row(row)
        cur.execute(sql("02_constraints.sql"))
        cur.execute(sql("03_splits.sql"))
        checks = frame(con, sql("04_checks.sql").split(";", 1)[1])
        print(checks.to_string())
        if not checks["ok"].all():
            raise SystemExit("integrity or leakage check failed")
        stats = frame(con, sql("05_stats.sql").split(";", 1)[1])
        store, commit = Store(RESULTS), git_commit()
        for row in stats.itertuples(index=False):
            unit = "share" if row.topic == "missing_rate" else "count"
            store.add_fact(
                "data/" + row.topic, row.name, row.value, unit, "sql/05_stats.sql", commit
            )
        print(stats.to_string())
        slices = frame(con, sql("06_label_distribution_by_slice.sql").split(";", 1)[1])
        slices.to_csv(REPO / "results" / "label_distribution_by_slice.csv", index=False)
        for split in ("train", "dev", "policy"):
            export_split(con, split)
        pairs = frame(con, sql("07_training_pairs.sql").split(";", 1)[1])
        pairs.to_parquet(DATA / "training_pairs.parquet")
        catalogue = frame(
            con,
            "SELECT product_id, title, brand, bullet_point, description, color FROM esci.products"
            " WHERE product_locale = 'us' ORDER BY product_id",
        )
        catalogue.to_parquet(DATA / "catalogue.parquet", row_group_size=100_000)
        print("catalogue", len(catalogue), "training queries", len(pairs))


if __name__ == "__main__":
    main()
