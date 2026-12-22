"""Copy load-test files into the results store and derive sustainable throughput and cost.

Sustainable QPS is the highest tested arrival rate at which the median p95 of the repeats is
within the 500 ms budget and nothing was refused or dropped. If the highest tested rate still
passes, the value is only a lower bound and `sustainable_is_lower_bound` is 1. Cost uses the
public EC2 price in configs/serving_price.yaml, so it is a projection.
"""

import json
import sys
from pathlib import Path
from statistics import median

import yaml
from ranking_eval import Store

BUDGET_MS = 500.0
PLAIN = (
    ("qps", "1/s"),
    ("cpu_s_per_query", "s"),
    ("rss_bytes", "bytes_resident"),
    ("rerank_rate", "share"),
)


def facts_of(data: dict, price: dict) -> dict[str, tuple[float, str]]:
    modes: dict[str, list[dict]] = {}
    for row in data["rows"]:
        mode = f"closed {row['VUS']}" if row["MODE"] == "closed" else f"open {row['RATE']}"
        modes.setdefault(mode, []).append(row)
    out: dict[str, tuple[float, str]] = {}
    passed: list[tuple[float, bool]] = []
    for mode, rows in modes.items():
        out[f"{mode} repeats"] = len(rows), "count"
        for name, unit in PLAIN:
            out[f"{mode} {name}"] = median(r[name] for r in rows), unit
        lost = sum(r["failed"] + r["dropped"] for r in rows)
        out[f"{mode} failed"] = lost, "count"
        for stage in [k for k, v in rows[0].items() if isinstance(v, dict)]:
            for stat in rows[0][stage]:
                values = [r[stage][stat] for r in rows if stage in r]
                out[f"{mode} {stage} {stat}"] = median(values), "ms"
                if stage == "latency" and stat == "p95" and len(values) > 1:
                    out[f"{mode} latency p95 worst repeat"] = max(values), "ms"
        p95 = out[f"{mode} latency p95"][0]
        if mode.startswith("open"):
            passed.append((rows[0]["RATE"], p95 <= BUDGET_MS and lost == 0))
        elif mode == "closed 5":
            out["meets_budget"] = float(p95 <= BUDGET_MS and lost == 0), "bool"
    sustainable = max((rate for rate, ok in passed if ok), default=0.0)
    out["sustainable_qps"] = sustainable, "1/s"
    out["sustainable_is_lower_bound"] = float(bool(passed) and passed[-1][1]), "bool"
    if sustainable:
        out["usd_per_1k_queries"] = price["usd_per_hour"] / (sustainable * 3600) * 1000, "USD"
    return out


def main() -> None:
    price = yaml.safe_load(Path("configs/serving_price.yaml").read_text())
    store = Store("results/results.sqlite")
    for file in sys.argv[1:]:
        data = json.loads(Path(file).read_text())
        topic = "load/" + Path(file).stem
        context = f"SLURM {data['job']}, 4 cores EPYC Turin, 8 GB, container image, k6 on another node, {data['label']}"
        out = facts_of(data, price)
        facts = {name: (value, unit, context) for name, (value, unit) in out.items()}
        store.add_facts(topic, facts, data["git_commit"], replace_topic=True)
        print(
            topic, "sustainable", out["sustainable_qps"][0], "meets budget", out.get("meets_budget")
        )


if __name__ == "__main__":
    main()
