"""Quality of one side of the regression gate, from the rankings that gate_measure.py wrote.

Always run with the base branch's harness, queries and labels. Three views: the judged pool
(Protocol A) isolates the ranker; `search_*` is the complete search over the small catalogue;
`<retriever>_recall@100` looks at each retriever's own list. The last is needed because fusion
hides a broken retriever: the healthy one covers for it. The small-catalogue numbers are only for
this gate and are never reported.
"""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from ranking_eval import per_query_metrics


def quality(rankings: Path, questions: Path) -> dict[str, float]:
    qrels = pd.read_parquet(questions / "qrels.parquet")
    names = list(pd.read_parquet(questions / "queries.parquet")["query_id"])

    def mean(view: str, protocol: str) -> dict[str, float]:
        run = pd.read_parquet(rankings / f"{view}.parquet")
        values = per_query_metrics(run, qrels, names, protocol)
        return {m: float(np.nanmean(v)) for m, v in values.items()}

    out = mean("pool", "A")
    search = mean("search", "B")
    out |= {f"search_{m}": search[m] for m in ("ndcg@10", "recall@100", "irrelevant@5")}
    for view in sorted({p.stem for p in rankings.glob("*.parquet")} - {"pool", "search"}):
        out[f"{view}_recall@100"] = mean(view, "B")["recall@100"]
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rankings", type=Path, required=True)
    parser.add_argument("--questions", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True, help="JSON to extend")
    args = parser.parse_args()
    known = json.loads(args.out.read_text()) if args.out.exists() else {}
    args.out.write_text(json.dumps(known | quality(args.rankings, args.questions), indent=1))
    print(args.out.read_text())


if __name__ == "__main__":
    main()
