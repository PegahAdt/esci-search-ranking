"""Print the stored comparisons of a split as a markdown table, read-only (no test-split access).

usage: python scripts/comparisons.py SPLIT [--slices]
"""

import argparse
from pathlib import Path

from ranking_eval import Store
from ranking_eval.report import comparisons_table

parser = argparse.ArgumentParser()
parser.add_argument("split")
parser.add_argument("--slices", action="store_true")
args = parser.parse_args()
print(
    comparisons_table(
        Store(Path(__file__).parents[1] / "results/results.sqlite"), args.split, slices=args.slices
    )
)
