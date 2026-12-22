"""Command line: load-queries, evaluate, compare, report."""

import argparse
import json
import os
from pathlib import Path

import pandas as pd

from .evaluate import compare_systems, evaluate_run
from .report import comparisons_table, systems_table
from .store import Store
from .testlock import git_commit, guard


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ranking-eval", description=__doc__)
    parser.add_argument("--store", type=Path, default=Path("results/results.sqlite"))
    parser.add_argument("--access-log", type=Path, default=Path("results/test_access.jsonl"))
    sub = parser.add_subparsers(dest="command", required=True)

    def add(name: str, text: str) -> argparse.ArgumentParser:
        p = sub.add_parser(name, help=text, description=text)
        p.add_argument("--split", default="dev")
        p.add_argument("--final", action="store_true", help="required for the test split")
        p.add_argument("--reason", default="")
        return p

    p = add("load-queries", "register a split's query order and slices")
    p.add_argument("queries", type=Path, help="parquet: query_id plus slice_* columns")
    p = add("evaluate", "score a ranking file and store it with intervals")
    p.add_argument("run", type=Path, help="parquet: query_id, product_id, score")
    p.add_argument("--qrels", type=Path, required=True)
    p.add_argument("--protocol", choices=["A", "B"], required=True)
    p.add_argument("--system", required=True)
    p.add_argument("--variant", required=True)
    p.add_argument("--artifact", required=True, help="what produced the scores")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--config", default="{}", help="JSON")
    p = add("compare", "paired comparison of two stored systems")
    p.add_argument("a", help="system/variant")
    p.add_argument("b", help="system/variant")
    p.add_argument("--name", required=True)
    p.add_argument("--protocol", choices=["A", "B"], required=True)
    p.add_argument("--metric", default="ndcg@10")
    p.add_argument("--kind", choices=["primary", "exploratory"], default="exploratory")
    p.add_argument("--slices", action="store_true")
    add("report", "print the tables of a split")
    return parser


def split_name(text: str) -> tuple[str, str]:
    system, _, variant = text.partition("/")
    return system, variant


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    if args.command != "report":
        guard(args.split, final=args.final, reason=args.reason, log=args.access_log)
    store = Store(args.store)
    commit = git_commit()
    if args.command == "load-queries":
        frame = pd.read_parquet(args.queries)
        slices = {
            c.removeprefix("slice_"): [str(v) for v in frame[c]]
            for c in frame.columns
            if c.startswith("slice_")
        }
        store.set_queries(args.split, [str(q) for q in frame["query_id"]], slices)
    elif args.command == "evaluate":
        run_id = evaluate_run(
            store,
            pd.read_parquet(args.run).astype({"query_id": str}),
            pd.read_parquet(args.qrels).astype({"query_id": str}),
            split=args.split,
            protocol=args.protocol,
            system=args.system,
            variant=args.variant,
            artifact=args.artifact,
            seed=args.seed,
            config=json.loads(args.config),
            git_commit=commit,
            job=os.environ.get("SLURM_JOB_ID", "local"),
        )
        print(run_id)
    elif args.command == "compare":
        result = compare_systems(
            store,
            name=args.name,
            a=split_name(args.a),
            b=split_name(args.b),
            split=args.split,
            protocol=args.protocol,
            metric=args.metric,
            kind=args.kind,
            git_commit=commit,
            with_slices=args.slices,
        )
        print(result)
    else:
        for protocol in "AB":
            print(f"\n## Protocol {protocol}, {args.split}\n")
            print(systems_table(store, args.split, protocol))
        print(f"\n## Comparisons, {args.split}\n")
        print(comparisons_table(store, args.split))
    store.close()
