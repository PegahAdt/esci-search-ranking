"""Group the hand-labelled dev failures (results/failure_causes_dev.csv) by cause and stage."""

import pandas as pd

labels = pd.read_csv("results/failure_causes_dev.csv", dtype={"query_id": str})
cases = pd.read_csv("results/failures_dev.csv", dtype={"query_id": str})
data = labels.merge(cases[["query_id", "query"]], on="query_id", validate="one_to_one")
print("| Cause | Stage | Queries | Examples |\n| --- | --- | --- | --- |")
for (cause, stage), group in data.groupby(["cause", "stage"], sort=False):
    examples = "; ".join(
        f"`{q}` ({n})" for q, n in zip(group["query"][:3], group["note"][:3], strict=True)
    )
    print(f"| {cause} | {stage} | {len(group)} | {examples} |")

# Counts for the documents, so that no count is typed by hand.
if "--record" in __import__("sys").argv:
    from ranking_eval import Store, git_commit

    groups = {
        "label gap": data["stage"].str.startswith("evaluation"),
        "retrieval, misspellings": data["stage"].str.startswith("retrieval ("),
        "retrieval, names": data["stage"].eq("retrieval"),
        "fusion": data["stage"].eq("fusion"),
        "reranker": data["stage"].eq("reranker"),
        "attribute": data["stage"].eq("retrieval and reranker"),
    }
    facts = {k: (float(v.sum()), "queries", "hand-labelled by Claude") for k, v in groups.items()}
    facts["total"] = (float(len(data)), "queries", "random dev failures, lowest fifth")
    facts["retrieval, all"] = (
        facts["retrieval, misspellings"][0] + facts["retrieval, names"][0],
        "queries",
        "",
    )
    assert sum(v.sum() for v in groups.values()) == len(data)
    Store("results/results.sqlite").add_facts(
        "failures/dev", facts, git_commit(), replace_topic=True
    )
