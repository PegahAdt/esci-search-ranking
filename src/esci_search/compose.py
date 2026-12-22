"""Build system rankings from stored pieces: fuse lists, or rerank the head of a list."""

import argparse

import numpy as np
import pandas as pd
from ranking_eval import guard

from .data import load_catalogue
from .fusion import rerank_head, rrf
from .paths import REPO, RUNS
from .provenance import stamp


def ranked_rows(run: pd.DataFrame, position: pd.Series) -> dict[str, np.ndarray]:
    """Catalogue rows per query, best first, ties by product id."""
    run = run.assign(row=position.loc[run["product_id"]].to_numpy())
    run = run.sort_values(["query_id", "score", "row"], ascending=[True, False, True])
    return {str(q): g.to_numpy() for q, g in run.groupby("query_id", sort=False)["row"]}


def flat(ranked: dict[str, tuple[np.ndarray, np.ndarray]], ids: np.ndarray) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "query_id": np.repeat(list(ranked), [len(r) for r, _ in ranked.values()]),
            "product_id": ids[np.concatenate([r for r, _ in ranked.values()])],
            "score": np.concatenate([s for _, s in ranked.values()]).astype(np.float64),
        }
    )


def matched(run: pd.DataFrame) -> pd.DataFrame:
    """BM25 gives 0 to a product that shares no word with the query. That is not a rank."""
    return run[run["score"] > 0]


def fuse(
    a: pd.DataFrame,
    b: pd.DataFrame,
    position: pd.Series,
    weights: list[float],
    k: float,
    keep: int | None,
):
    left, right = ranked_rows(matched(a), position), ranked_rows(b, position)
    empty = np.array([], dtype=np.int64)
    out = {}
    for q in sorted(left.keys() | right.keys()):
        rows, scores = rrf([left.get(q, empty), right.get(q, empty)], weights, k)
        out[q] = (rows[:keep], scores[:keep])
    return flat(out, position.index.to_numpy())


def rerank(
    first: pd.DataFrame,
    scored: pd.DataFrame,
    position: pd.Series,
    depth: int | None,
    keep: int | None = 200,
    first_weight: float = 0.0,
    k: float = 60.0,
):
    """Reorder the top `depth` of `first` by the cross-encoder scores in `scored`.

    See `rerank_head` for `first_weight`. A depth of None reranks everything (a judged pool).
    """
    lists = ranked_rows(first, position)
    row = position.loc[scored["product_id"]].to_numpy()
    new = dict(zip(zip(scored["query_id"], row, strict=True), scored["score"], strict=True))
    out = {}
    for q, rows in lists.items():
        rows = rows[:keep]
        head = np.array([new[(q, r)] for r in rows[:depth]])
        out[q] = rerank_head(rows, head, first_weight, k)
    return flat(out, position.index.to_numpy())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    f = sub.add_parser("fuse")
    f.add_argument("--sparse", required=True)
    f.add_argument("--dense", required=True)
    f.add_argument("--dense-weight", type=float, default=1.0)
    f.add_argument("--k", type=float, default=60.0)
    r = sub.add_parser("rerank")
    r.add_argument("--first", required=True)
    r.add_argument("--scores", required=True)
    r.add_argument("--depth", type=int, default=50)
    r.add_argument("--first-weight", type=float, default=0.0)
    r.add_argument("--k", type=float, default=60.0)
    for p in (f, r):
        p.add_argument("--name", required=True)
        p.add_argument("--split", action="append", required=True)
        p.add_argument("--final", action="store_true")
        p.add_argument("--reason", default="")
    args = parser.parse_args()
    for split in args.split:
        log = REPO / "results" / "test_access.jsonl"
        guard(split, final=args.final, reason=args.reason, log=log)
    ids = load_catalogue(["product_id"])["product_id"]
    position = pd.Series(np.arange(len(ids)), index=ids)
    out = RUNS / args.name
    out.mkdir(parents=True, exist_ok=True)
    for split in args.split:
        for protocol in "AB":

            def read(name: str, split: str = split, protocol: str = protocol) -> pd.DataFrame:
                return pd.read_parquet(RUNS / name / f"{split}.{protocol}.parquet")

            if args.mode == "fuse":
                keep = 200 if protocol == "B" else None
                run = fuse(
                    read(args.sparse),
                    read(args.dense),
                    position,
                    [1.0, args.dense_weight],
                    args.k,
                    keep,
                )
            else:  # in protocol A the whole judged pool is reranked
                depth, keep = (args.depth, 200) if protocol == "B" else (None, None)
                first, scores = read(args.first), read(args.scores)
                run = rerank(first, scores, position, depth, keep, args.first_weight, args.k)
            stamp(out)
            run.to_parquet(out / f"{split}.{protocol}.parquet")


if __name__ == "__main__":
    main()
