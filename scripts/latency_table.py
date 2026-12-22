"""Print the latency table of one load-test tag from the store."""

import sys

from ranking_eval import Store
from ranking_eval.report import table


def main() -> None:
    store, rows = Store("results/results.sqlite"), []
    topics = [
        t
        for (t,) in store.db.execute(
            "SELECT DISTINCT topic FROM facts WHERE topic LIKE ? ORDER BY topic",
            (f"load/{sys.argv[1]}.%",),
        )
    ]
    for topic in topics:
        f = store.facts(topic)
        name = topic.split(".", 1)[1]
        for n in (1, 5, 10, 25):
            if f"closed {n} qps" in f:
                lat = [f"{f[f'closed {n} latency {s}']:.0f}" for s in ("mean", "p50", "p95", "p99")]
                rows.append(
                    [
                        name,
                        str(n),
                        *lat,
                        f"{f[f'closed {n} qps']:.1f}",
                        f"{f[f'closed {n} cpu_s_per_query']:.3f}",
                        f"{f[f'closed {n} rss_bytes'] / 1e9:.2f}",
                    ]
                )
        cost = f.get("usd_per_1k_queries")
        rows.append(
            [
                name,
                "sustainable",
                "",
                "",
                "",
                "",
                ("&ge; " if f["sustainable_is_lower_bound"] else "")
                + f"{f['sustainable_qps']:.1f}",
                f"US${cost:.2g} per 1k (projected)" if cost else "none within budget",
                "",
            ]
        )
    print(
        table(
            ["System", "Clients", "Mean ms", "p50", "p95", "p99", "QPS", "CPU s/query", "RSS GB"],
            rows,
        )
    )


if __name__ == "__main__":
    main()
