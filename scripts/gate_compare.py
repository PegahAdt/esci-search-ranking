"""Decide whether a change may merge. Exit code 1 blocks it. Prints a Markdown table.

- Each retriever's own Recall@100 has the same limit as nDCG@10. Without it a broken BM25 passed,
  because dense retrieval covered for it after fusion.
- nDCG@10 is compared with the committed baseline, so small losses cannot add up over many PRs.
- Irrelevant@5 may not rise at all, and p95 may not rise by more than 15%. Both are compared with
  the base branch measured in the same job, because INT8 results and speed depend on the CPU.
"""

import argparse
import json
from pathlib import Path
from statistics import median

DROP, P95_RISE = 0.005, 0.15
RECALL = "_recall@100"


def verdicts(baseline: dict, base: dict, head: dict) -> list[tuple[str, float, float, str, bool]]:
    rows = []
    quality = {
        "ndcg@10": "nDCG@10",
        "search_ndcg@10": "Search nDCG@10, small catalogue",
        **{k: k.replace("_recall@100", " alone, Recall@100") for k in baseline if RECALL in k},
    }
    for key, label in quality.items():
        for name, reference in (("committed baseline", baseline), ("base branch", base)):
            # A stage that vanished from the change counts as 0, so it cannot pass unseen.
            old, new = reference[key], head.get(key, 0.0)
            rows.append((f"{label} vs {name}", old, new, f"drop <= {DROP}", old - new <= DROP))
    old, new = base["irrelevant@5"], head["irrelevant@5"]
    rows.append(("Irrelevant@5 vs base branch", old, new, "no rise", new - old <= 1e-12))
    old, new = base["p95_ms"], head["p95_ms"]
    rule = f"rise <= {P95_RISE:.0%}"
    rows.append(("p95 latency, ms, vs base branch", old, new, rule, new <= old * (1 + P95_RISE)))
    return rows


def merge(paths: list[Path]) -> dict:
    """Quality from the first file; p95 is the median over all repeats."""
    runs = [json.loads(p.read_text()) for p in paths]
    return {**runs[0], "p95_ms": median(r["p95_ms"] for r in runs)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--base", type=Path, nargs="+", required=True)
    parser.add_argument("--head", type=Path, nargs="+", required=True)
    parser.add_argument("--comment", type=Path)
    args = parser.parse_args()
    rows = verdicts(json.loads(args.baseline.read_text()), merge(args.base), merge(args.head))
    passed = all(row[-1] for row in rows)
    lines = [
        f"### Regression gate: {'passed' if passed else 'FAILED'}",
        "",
        "Judged pool (Protocol A) unless stated, fixed dev subset, INT8 model.",
        "",
    ]
    lines += [
        "| Check | Reference | This change | Rule | Result |",
        "| --- | --- | --- | --- | --- |",
    ]
    lines += [
        f"| {n} | {a:.4f} | {b:.4f} | {rule} | {'pass' if ok else '**fail**'} |"
        for n, a, b, rule, ok in rows
    ]
    text = "\n".join(lines)
    print(text)
    if args.comment:
        args.comment.write_text(text + "\n")
    raise SystemExit(0 if passed else 1)


if __name__ == "__main__":
    main()
