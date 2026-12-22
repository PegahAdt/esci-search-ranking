"""Draw the report's figures from stored results into docs/figures/. Nothing is typed by hand."""

import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from ranking_eval import Store
from ranking_eval.stats import bootstrap

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "docs" / "figures"
# Validated default palette, first three slots; ink and grid from the same reference.
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams |= {
    "font.family": "sans-serif", "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": GRID, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 1, "axes.axisbelow": True, "axes.spines.top": False,
    "axes.spines.right": False, "axes.spines.left": False, "xtick.major.size": 0,
    "ytick.major.size": 0, "lines.linewidth": 2, "svg.hashsalt": "esci", "svg.fonttype": "none",
}  # fmt: skip


def save(figure, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    figure.savefig(OUT / name, bbox_inches="tight", metadata={"Date": None})
    plt.close(figure)
    print(name)


def line(axis, x, y, color, label, **more) -> None:
    axis.plot(x, y, color=color, label=label, marker="o", markersize=6, markeredgecolor="white",
              markeredgewidth=1.5, **more)  # fmt: skip


def tradeoff() -> None:
    data = pd.read_csv(REPO / "results" / "gate_tradeoff_dev.csv")
    figure, axis = plt.subplots(figsize=(7, 4.2))
    x = data["rerank_cpu_ms"]
    axis.fill_between(x, data["gate_lo"], data["gate_hi"], color=BLUE, alpha=0.1, linewidth=0)
    axis.plot(
        x,
        data["oracle"],
        color=MUTED,
        linewidth=1.5,
        linestyle=(0, (4, 3)),
        label="Oracle (upper limit)",
    )
    line(axis, x, data["shallow"], AQUA, "Fixed shallower depth, same cost")
    line(axis, x, data["random"], ORANGE, "Random routing, same rate")
    line(axis, x, data["gate"], BLUE, "Gate (band: 95% CI)")
    axis.set_xlabel("Mean rerank CPU time per query, ms (left: never rerank, right: always)")
    axis.set_ylabel("nDCG@10, full corpus")
    axis.set_title("What the gate buys on dev", loc="left", fontsize=12, weight="bold")
    axis.legend(frameon=False, loc="lower right", fontsize=9)
    save(figure, "gate_tradeoff.svg")


def depth() -> None:
    store, depths = Store(REPO / "results" / "results.sqlite"), (10, 25, 50, 100)
    panels = (
        ("ndcg@10", "nDCG@10, unlabelled = 0"),
        ("ndcg@10_condensed", "nDCG@10, labelled products only"),
        ("unjudged@10", "Unlabelled share of top 10"),
    )
    figure, axes = plt.subplots(1, 3, figsize=(10, 3.2), constrained_layout=True)
    for axis, (metric, title) in zip(axes, panels, strict=True):
        for tag, color, label in (
            ("", ORANGE, "Teacher alone decides"),
            ("_w1", BLUE, "Mixed with first-stage order (served)"),
        ):
            points = []
            for d in depths:
                variant = f"teacher_bullets{'' if d == 50 else f'_d{d}'}{tag}"
                seeds = store.seed_matrix("5", variant, "dev", "B", metric)
                points.append(bootstrap(np.asarray(seeds.mean(axis=0)), 2000))
            x = np.arange(len(depths))
            band = [p.lo for p in points], [p.hi for p in points]
            axis.fill_between(x, *band, color=color, alpha=0.1, linewidth=0)
            line(axis, x, [p.value for p in points], color, label)
        axis.set_xticks(x, depths)
        axis.set_title(title, loc="left", fontsize=10, weight="bold")
        axis.set_xlabel("Rerank depth")
    figure.legend(
        *axes[0].get_legend_handles_labels(), frameon=False, loc="outside lower left", ncols=2
    )
    save(figure, "depth.svg")


def reliability() -> None:
    data = pd.read_csv(REPO / "results" / "reliability.csv")
    data = data[data["where"] == "policy, cross-fitted"]
    figure, axis = plt.subplots(figsize=(4.6, 4.4))
    axis.plot([0, 1], [0, 1], color=MUTED, linewidth=1.5, linestyle=(0, (4, 3)), label="Perfect")
    styles = {
        "uncalibrated": (ORANGE, "Raw"),
        "temperature": (AQUA, "Temperature"),
        "isotonic": (BLUE, "Isotonic"),
    }
    for name, (color, label) in styles.items():
        part = data[data["method"] == name]
        line(axis, part["predicted"], part["observed"], color, label)
    axis.set(xlim=(0, 1), ylim=(0, 1), xlabel="Predicted P(Exact)", ylabel="Observed share Exact")
    axis.set_title("Calibration on policy, cross-fitted", loc="left", fontsize=12, weight="bold")
    axis.legend(frameon=False, fontsize=9)
    save(figure, "reliability.svg")


def systems() -> None:
    """Quality on the test split (dev with FIGURE_SPLIT=dev) against measured latency."""
    store, split = (
        Store(REPO / "results" / "results.sqlite"),
        os.environ.get("FIGURE_SPLIT", "test"),
    )
    points = (
        ("1/bm25_tuned", "bm25.t1", "1 BM25", ORANGE),
        ("2/bge_zero", "dense.t1", "2 zero-shot bi-encoder", ORANGE),
        ("3/bm25_minilm_tuned", "bm25_ce.t1", "3 BM25 + MiniLM", ORANGE),
        ("4/fused", "fused.t1", "4 fused", BLUE),
        ("6/fused_student", "fused_ce.t1", "6 + student (deployed)", BLUE),
        ("7/gated_student", "gated.t1", "7 + gate", BLUE),
    )
    figure, axis = plt.subplots(figsize=(7, 4.2))
    for name, load, label, color in points:
        q = bootstrap(
            np.asarray(store.seed_matrix(*name.split("/"), split, "B", "ndcg@10").mean(0))
        )
        x = store.facts(f"load/final.{load}")["closed 5 latency p95"]
        axis.errorbar(x, q.value, yerr=[[q.value - q.lo], [q.hi - q.value]], color=color,
                      marker="o", markersize=8, markeredgecolor="white", linewidth=1.5)  # fmt: skip
        below = name.startswith("7")
        axis.annotate(label, (x, q.value), xytext=(8, -12 if below else 6),
                      textcoords="offset points", fontsize=9)  # fmt: skip
    axis.axvline(500, color=MUTED, linewidth=1.5, linestyle=(0, (4, 3)))
    axis.annotate("budget", (500, 0), xycoords=("data", "axes fraction"), xytext=(4, 6),
                  textcoords="offset points", fontsize=9, color=MUTED)  # fmt: skip
    for color, label in ((ORANGE, "Off-the-shelf baselines"), (BLUE, "Ours")):
        axis.plot([], [], color=color, marker="o", linestyle="", label=label)
    axis.set_xscale("log")
    ticks = [10, 20, 50, 100, 200, 500, 1000]
    axis.set_xticks(ticks, ticks)
    axis.minorticks_off()
    axis.set_xlim(10, 1800)
    axis.set_xlabel("p95 latency with 5 clients, ms (log scale)")
    axis.set_ylabel("nDCG@10, full corpus")
    axis.set_title(
        f"Quality against latency, {split} split", loc="left", fontsize=12, weight="bold"
    )
    axis.legend(frameon=False, loc="upper left", fontsize=9)
    save(figure, "systems.svg")


def sweep() -> None:
    """Gate thresholds and fixed depths, each measured at 10 requests per second."""
    store = Store(REPO / "results" / "results.sqlite")
    quality = store.facts("gate_study")
    gate = [
        (store.facts(f"load/sweep.gated.t1.r{r}"), quality[f"gate rate {float(r):.2f}"])
        for r in ("0", "0.25", "0.5", "0.75", "1")
    ]
    fixed = [
        (store.facts(f"load/sweep.fused_ce.t1.d{d}"), quality[f"depth {d}"])
        for d in (5, 10, 15, 20)
    ]
    fixed = [gate[0], *fixed, gate[-1]]
    panels = (
        ("open 10.0 latency mean", 1, "Mean latency, ms"),
        ("open 10.0 cpu_s_per_query", 1000, "CPU time per query, ms"),
        ("open 10.0 latency p95", 1, "p95 latency, ms"),
    )
    figure, axes = plt.subplots(1, 3, figsize=(10, 3.4), sharey=True, constrained_layout=True)
    for axis, (key, factor, title) in zip(axes, panels, strict=True):
        for points, color, label in (
            (fixed, AQUA, "Fixed depth 0 to 25"),
            (gate, BLUE, "Gate, rerank rate 0 to 1"),
        ):
            line(axis, [f[key] * factor for f, _ in points], [q for _, q in points], color, label)
        axis.set_xlabel(title)
    axes[0].set_ylabel("nDCG@10, full corpus")
    figure.suptitle(
        "Gate and fixed depth at 10 requests per second, dev",
        x=0.01,
        ha="left",
        fontsize=12,
        weight="bold",
    )
    figure.legend(
        *axes[0].get_legend_handles_labels(), frameon=False, loc="outside lower left", ncols=2
    )
    save(figure, "gate_sweep.svg")


if __name__ == "__main__":
    for wanted in sys.argv[1:] or ["tradeoff", "depth", "reliability", "sweep", "systems"]:
        globals()[wanted]()
