"""Drive k6 against a running server and collect latency, throughput, CPU and memory."""

import argparse
import json
import os
import re
import socket
import statistics
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path


def scrape(url: str) -> dict[str, float]:
    text = urllib.request.urlopen(f"{url}/metrics", timeout=30).read().decode()
    wanted = ("process_cpu_seconds_total", "process_resident_memory_bytes")
    return {m[0]: float(m[1]) for m in re.findall(r"^(\w+) (\S+)$", text, re.M) if m[0] in wanted}


def k6(url: str, queries: Path, seconds: int, **mode: object) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "summary.json"
        env = {
            **os.environ,
            "URL": url,
            "QUERIES": str(queries),
            "OUT": str(out),
            "DURATION": str(seconds),
        }
        env |= {k: str(v) for k, v in mode.items()}
        env.pop("http_proxy", None)
        script = Path(__file__).with_name("search.js")
        before, start = scrape(url), time.time()
        subprocess.run(
            ["k6", "run", "--quiet", str(script)], env=env, check=True, stdout=subprocess.DEVNULL
        )
        after, elapsed = scrape(url), time.time() - start
        m = json.loads(out.read_text())

    def value(name: str, stat: str) -> float:
        return float(m.get(name, {}).get("values", {}).get(stat, 0.0))

    answered = value("answered", "count")
    # CPU covers warm-up too, so it is divided by every request k6 sent.
    everything = value("http_reqs", "count")
    row = {
        **mode,
        "answered": answered,
        "failed": value("failures", "count"),
        "qps": value("answered_in_window", "count") / seconds,
    }
    row |= {"dropped": value("dropped_iterations", "count"), "elapsed": elapsed}
    row["rerank_rate"] = value("reranked", "count") / answered if answered else 0.0
    row["cpu_s_per_query"] = (
        after["process_cpu_seconds_total"] - before["process_cpu_seconds_total"]
    ) / everything
    row["rss_bytes"] = after["process_resident_memory_bytes"]
    for stage in [
        "latency",
        *(f"stage_{s}" for s in ("bm25", "encode", "ann", "fuse", "gate", "rerank", "total")),
    ]:
        if stage in m:
            row[stage] = {
                k: value(stage, s)
                for k, s in (("mean", "avg"), ("p50", "p(50)"), ("p95", "p(95)"), ("p99", "p(99)"))
            }
    return row


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--queries", type=Path, required=True, help="JSON list")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--label", required=True)
    parser.add_argument("--seconds", type=int, default=30)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--budget-ms", type=float, default=500)
    parser.add_argument("--clients", type=int, nargs="*", default=[1, 5, 10, 25])
    parser.add_argument(
        "--rates",
        type=float,
        nargs="*",
        help="fixed arrival rates; default: 0.5-1.1 of the closed-loop maximum",
    )
    args = parser.parse_args()
    for _ in range(300):
        try:
            health = json.load(urllib.request.urlopen(f"{args.url}/healthz", timeout=5))
            break
        except OSError:
            time.sleep(1)
    else:
        raise SystemExit("server never became healthy")
    rows = []
    for n in args.clients:
        rows.append(k6(args.url, args.queries, args.seconds, MODE="closed", VUS=n))
        print(
            args.label,
            n,
            "clients",
            round(rows[-1]["qps"], 1),
            "qps p95",
            round(rows[-1]["latency"]["p95"]),
            flush=True,
        )
    top = max(r["qps"] for r in rows)
    # Raise the rate by a tenth of the closed-loop maximum until the median of the repeats breaks
    # the budget at two rates in a row, so that one stall cannot decide the result.
    rates = args.rates or [round(top * f / 10, 2) for f in range(5, 25)]
    over = 0
    for rate in rates:
        tail = []
        for repeat in range(args.repeats):
            row = k6(args.url, args.queries, args.seconds, MODE="open", RATE=rate, REPEAT=repeat)
            rows.append(row)
            tail.append(row.get("latency", {}).get("p95", float("inf")))
        print(args.label, rate, "per second: p95", [round(t) for t in tail], flush=True)
        over = over + 1 if statistics.median(tail) > args.budget_ms else 0
        if over == 2 and args.rates is None:
            break
    result = {
        "label": args.label,
        "health": health,
        "client_host": socket.gethostname(),
        "url": args.url,
        "rows": rows,
    }
    result["git_commit"] = os.environ.get("RANKING_EVAL_COMMIT", "live tree")
    result["job"] = os.environ.get("SLURM_JOB_ID", "local")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
