"""System 0: the judged pool in random order (A), and BM25's top 50 in random order (B)."""

import argparse

import numpy as np
import pandas as pd

from .data import load_split
from .paths import RUNS
from .provenance import stamp


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates", default="bm25_tuned")
    parser.add_argument("--split", required=True)
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--reason", default="")
    args = parser.parse_args()
    _, qrels = load_split(args.split, args.final, args.reason)
    top = pd.read_parquet(RUNS / args.candidates / f"{args.split}.B.parquet")
    top = top.sort_values(["query_id", "score", "product_id"], ascending=[True, False, True])
    top = top.groupby("query_id", sort=False).head(50)
    for seed in range(3):
        rng = np.random.default_rng(seed)
        out = RUNS / f"random_s{seed}"
        out.mkdir(parents=True, exist_ok=True)
        for protocol, frame in (("A", qrels), ("B", top)):
            run = frame[["query_id", "product_id"]].assign(score=rng.random(len(frame)))
            run.to_parquet(out / f"{args.split}.{protocol}.parquet")
        stamp(out)


if __name__ == "__main__":
    main()
