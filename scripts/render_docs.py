"""Fill documents with numbers from the results store, so that no result is ever typed by hand.

Sources are docs/templates/*.md. Placeholders, with | between arguments:
  {{ci SYSTEM/VARIANT|SPLIT|PROTOCOL|METRIC}}      0.3420 [0.3290, 0.3551]
  {{val SYSTEM/VARIANT|SPLIT|PROTOCOL|METRIC}}     0.3420
  {{cmp NAME|SPLIT|PROTOCOL|METRIC}}               +0.0238 [+0.0138, +0.0336], p = 0.0001
  {{cmpshort NAME|SPLIT|PROTOCOL|METRIC}}          +0.0238 [+0.0138, +0.0336]
  {{cmpslice NAME|SPLIT|PROTOCOL|METRIC|SLICE}}    +0.0238 [+0.0138, +0.0336], BH-adjusted p = 0.0001, n = 223
  {{fact TOPIC|NAME|FORMAT}}                       any stored fact, FORMAT such as .1f or .0%
  {{context TOPIC|NAME}}                           the note stored with a fact
  {{table SPLIT|PROTOCOL|METRIC,METRIC|SYSTEM/VARIANT,...}}   one row per system
  {{comparisons SPLIT}} or {{comparisons SPLIT|slices}}       all comparisons, or slice tests
  {{file PATH}}                                    the contents of a generated file
A missing number is an error; write TBD in the template while a run is outstanding.
`--check` fails if a rendered document differs from the committed one.
"""

import argparse
import re
import sys
from pathlib import Path

import numpy as np
from ranking_eval import Store
from ranking_eval.report import comparisons_table
from ranking_eval.stats import bootstrap

REPO = Path(__file__).resolve().parents[1]
TARGETS = {"README.md": "README.md"}  # everything else goes to docs/


class Renderer:
    def __init__(self, store: Store) -> None:
        self.store = store

    def interval(self, name: str, split: str, protocol: str, metric: str) -> tuple[float, ...]:
        system, variant = name.split("/", 1)
        runs = self.store.run_ids(system, variant, split, protocol)
        if len(runs) == 1:
            row = self.store.db.execute(
                "SELECT value, lo, hi FROM metrics WHERE run_id=? AND metric=? AND slice='all'",
                (runs[0], metric),
            ).fetchone()
            if row is None:
                raise KeyError(f"no {metric} for {name}")
            return tuple(row)
        seeds = self.store.seed_matrix(system, variant, split, protocol, metric)
        i = bootstrap(np.asarray(seeds.mean(axis=0)))
        return i.value, i.lo, i.hi

    def val(self, *args: str) -> str:
        return f"{self.interval(*args)[0]:.4f}"

    def ci(self, *args: str) -> str:
        value, lo, hi = self.interval(*args)
        return f"{value:.4f} [{lo:.4f}, {hi:.4f}]"

    def cmp(self, name: str, split: str, protocol: str, metric: str) -> str:
        row = self.store.db.execute(
            "SELECT delta, lo, hi, p FROM comparisons WHERE name=? AND split=? AND protocol=?"
            " AND metric=? AND slice='all'",
            (name, split, protocol, metric),
        ).fetchone()
        if row is None:
            raise KeyError(f"no comparison {name} {split} {protocol} {metric}")
        return f"{row[0]:+.4f} [{row[1]:+.4f}, {row[2]:+.4f}], p = {row[3]:.4f}"

    def cmpslice(self, name: str, split: str, protocol: str, metric: str, slice_: str) -> str:
        row = self.store.db.execute(
            "SELECT delta, lo, hi, p_adj, n FROM comparisons WHERE name=? AND split=?"
            " AND protocol=? AND metric=? AND slice=?",
            (name, split, protocol, metric, slice_),
        ).fetchone()
        if row is None or row[3] is None:
            raise KeyError(f"no slice comparison {name} {split} {protocol} {metric} {slice_}")
        return (
            f"{row[0]:+.4f} [{row[1]:+.4f}, {row[2]:+.4f}], BH-adjusted p = {row[3]:.4f},"
            f" n = {row[4]}"
        )

    def cmpshort(self, *args: str) -> str:
        return self.cmp(*args).split(", p = ")[0]

    def _fact(self, column: str, topic: str, name: str):
        row = self.store.db.execute(
            f"SELECT {column} FROM facts WHERE topic=? AND name=?", (topic, name)
        ).fetchone()
        if row is None:
            raise KeyError(f"no fact {topic} | {name}")
        return row[0]

    def fact(self, topic: str, name: str, form: str = ".4g") -> str:
        return format(self._fact("value", topic, name), form)

    def context(self, topic: str, name: str) -> str:
        return str(self._fact("context", topic, name))

    def table(self, split: str, protocol: str, metrics: str, names: str) -> str:
        wanted = metrics.split(",")
        lines = [
            "| System | Seeds | " + " | ".join(wanted) + " |",
            "| --- " * (len(wanted) + 2) + "|",
        ]
        for name in names.split(","):
            seeds = len(self.store.run_ids(*name.split("/", 1), split, protocol))
            cells = [self.ci(name, split, protocol, m) for m in wanted]
            lines.append(f"| {name.replace('/', ' ', 1)} | {seeds} | " + " | ".join(cells) + " |")
        return "\n".join(lines)

    def comparisons(self, split: str, slices: str = "") -> str:
        return comparisons_table(self.store, split, slices=slices == "slices")

    def file(self, path: str) -> str:
        return (REPO / path).read_text().rstrip()

    def render(self, text: str) -> str:
        def one(match: re.Match[str]) -> str:
            kind, _, rest = match[1].strip().partition(" ")
            if kind not in (
                "val",
                "ci",
                "cmp",
                "cmpshort",
                "cmpslice",
                "fact",
                "context",
                "table",
                "comparisons",
                "file",
            ):
                raise ValueError(f"unknown placeholder {match[0]}")
            return getattr(self, kind)(*[part.strip() for part in rest.split("|")])

        return re.sub(r"\{\{(.+?)\}\}", one, text)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    renderer, stale = Renderer(Store(REPO / "results" / "results.sqlite")), []
    for template in sorted((REPO / "docs" / "templates").glob("*.md")):
        target = REPO / TARGETS.get(template.name, f"docs/{template.name}")
        text = f"<!-- Generated from docs/templates/{template.name} by scripts/render_docs.py. Do not edit. -->\n"
        text += renderer.render(template.read_text())
        if args.check:
            if not target.exists() or target.read_text() != text:
                stale.append(str(target.relative_to(REPO)))
        else:
            target.write_text(text)
            print(target.relative_to(REPO))
    if stale:
        sys.exit("stale, run scripts/render_docs.py: " + ", ".join(stale))


if __name__ == "__main__":
    main()
