"""Count train queries that nearly repeat a query of another split. Queries only, no labels.

The one run on test (2026-12-22) used an earlier version that also read the test judgments file
into memory, unused; this version reads the queries file only (D30).

Exact repeats were removed from train when the splits were made (sql/03_splits.sql). This counts
what that rule lets through: the same text after removing punctuation and case, and the same
words in another order.
"""

import argparse
import re

from ranking_eval import Store, git_commit

from .data import load_queries
from .paths import RESULTS


def normalise(text: str) -> str:
    return " ".join(re.sub(r"[^\w\s]", " ", text.lower()).split())


def bag(text: str) -> str:
    return " ".join(sorted(normalise(text).split()))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--reason", default="")
    args = parser.parse_args()
    train = load_queries("train")["query"]
    facts = {}
    for split in ("dev", "policy", "test"):
        other = load_queries(split, args.final, args.reason)["query"]
        for rule, key in (("punctuation and case ignored", normalise), ("word order ignored", bag)):
            seen = set(map(key, train))
            count = sum(key(q) in seen for q in other)
            facts[f"train-{split}, {rule}"] = (
                float(count),
                "queries",
                f"{split} queries with a near-repeat in train",
            )
            print(split, rule, count)
    Store(RESULTS).add_facts("data/near_duplicates", facts, git_commit(), replace_topic=True)


if __name__ == "__main__":
    main()
