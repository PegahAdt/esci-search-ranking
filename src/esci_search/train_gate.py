"""Fit the gate on `policy`, choose its threshold there, and study the trade-off on `dev`.

Target: does reranking raise this query's Protocol B nDCG@10 by more than EPSILON?
Comparisons at the same rerank rate or the same mean cost: random routing, a fixed shallower
depth, an oracle that knows the true gain, never and always reranking.
"""

import argparse
import json

import numpy as np
import pandas as pd
from ranking_eval import Store, bootstrap, compare, git_commit, per_query_metrics
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .data import load_split
from .gate import FEATURES
from .paths import RESULTS, RUNS

EPSILON = 0.01
ALLOWED_LOSS = (
    0.0025  # half the non-inferiority margin, applied to policy when choosing the threshold
)
METRIC = "ndcg@10"


def quality(run: str, split: str) -> np.ndarray:
    queries, qrels = load_split(split)
    frame = pd.read_parquet(RUNS / run / f"{split}.B.parquet")
    return per_query_metrics(frame, qrels, list(queries["query_id"]), "B")[METRIC]


def table(first: str, second: str, split: str) -> pd.DataFrame:
    queries, _ = load_split(split)
    info = pd.read_parquet(RUNS / first / f"{split}.info.parquet").set_index("query_id")
    frame = info.loc[queries["query_id"], FEATURES].reset_index(drop=True)
    frame["without"], frame["with"] = quality(first, split), quality(second, split)
    frame["gain"] = frame["with"] - frame["without"]
    return frame


def routed(frame: pd.DataFrame, chosen: np.ndarray) -> np.ndarray:
    return np.where(chosen, frame["with"], frame["without"])


def top_share(scores: np.ndarray, rate: float) -> np.ndarray:
    """The `rate` share of queries with the highest score."""
    chosen = np.zeros(len(scores), dtype=bool)
    chosen[np.argsort(-scores, kind="stable")[: round(rate * len(scores))]] = True
    return chosen


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first", required=True, help="run of system 4 (fused), with .info files")
    parser.add_argument("--second", required=True, help="run of system 6 (always reranked)")
    parser.add_argument(
        "--depth-run", required=True, help="prefix of shallower runs: <prefix>_d<depth>"
    )
    parser.add_argument("--cost", required=True, help="JSON from bench_depth.py")
    parser.add_argument("--full-depth", type=int, required=True)
    parser.add_argument("--out", required=True, help="gate JSON to write")
    parser.add_argument("--artifact", required=True, help="named beside every stored number")
    parser.add_argument(
        "--quiet", action="store_true", help="fit only, store nothing (extra seeds)"
    )
    args = parser.parse_args()
    policy, dev = table(args.first, args.second, "policy"), table(args.first, args.second, "dev")
    x, y = policy[FEATURES].to_numpy(), (policy["gain"] > EPSILON).to_numpy()

    folds = StratifiedKFold(5, shuffle=True, random_state=0)
    linear = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))
    trees = HistGradientBoostingClassifier(
        max_depth=3, learning_rate=0.05, max_iter=150, random_state=0
    )
    p_linear = cross_val_predict(linear, x, y, cv=folds, method="predict_proba")[:, 1]
    p_trees = cross_val_predict(trees, x, y, cv=folds, method="predict_proba")[:, 1]

    def losses(p: np.ndarray) -> np.ndarray:
        return -np.log(np.clip(np.where(y, p, 1 - p), 1e-12, 1))

    better = compare(losses(p_linear), losses(p_trees))  # positive: trees have the lower loss
    linear.fit(x, y)
    scaler, model = linear[0], linear[1]

    # Threshold: rerank as few policy queries as possible while the cross-fitted loss of quality
    # against always reranking stays within half the margin.
    always = policy["with"].mean()
    rates = np.arange(0, 1.0001, 0.05)
    ok = [
        r for r in rates if always - routed(policy, top_share(p_linear, r)).mean() <= ALLOWED_LOSS
    ]
    rate = min(ok)
    threshold = (
        float(np.sort(p_linear)[::-1][max(0, round(rate * len(p_linear)) - 1)]) if rate > 0 else 1.1
    )
    gate = {
        "features": FEATURES,
        "mean": scaler.mean_.tolist(),
        "scale": scaler.scale_.tolist(),
        "coef": model.coef_[0].tolist(),
        "intercept": float(model.intercept_[0]),
        "threshold": threshold,
        "epsilon": EPSILON,
    }
    with open(args.out, "w") as handle:
        json.dump(gate, handle, indent=1)
    print("threshold", threshold, "policy rerank rate", rate)
    if args.quiet:
        return

    store, commit = Store(RESULTS), git_commit()

    def fact(name: str, value: float, unit: str, context: str) -> None:
        store.add_fact("gate", name, value, unit, f"{context}; {args.artifact}", commit)

    fact(
        "policy positives", y.mean(), "share", f"queries where reranking gains more than {EPSILON}"
    )
    fact("policy AUC logistic", roc_auc_score(y, p_linear), "score", "5-fold, policy")
    fact("policy AUC boosting", roc_auc_score(y, p_trees), "score", "5-fold, policy")
    fact("policy log loss logistic", log_loss(y, p_linear), "score", "5-fold, policy")
    fact("policy log loss boosting", log_loss(y, p_trees), "score", "5-fold, policy")
    fact(
        "boosting advantage",
        better.delta,
        "score",
        f"log loss difference, 95% CI {better.lo:.4f} to {better.hi:.4f}",
    )
    fact("chosen policy rerank rate", rate, "share", f"cross-fitted loss within {ALLOWED_LOSS}")
    p_dev = linear.predict_proba(dev[FEATURES].to_numpy())[:, 1]
    y_dev = (dev["gain"] > EPSILON).to_numpy()
    fact("dev AUC logistic", roc_auc_score(y_dev, p_dev), "score", "fitted on policy")
    fact("dev rerank rate at threshold", (p_dev >= threshold).mean(), "share", "")

    # Shallower depths, with their measured cost in CPU milliseconds per query.
    cost = {int(k): v for k, v in json.loads(open(args.cost).read())["rerank_cpu_ms"].items()}
    depths = sorted(d for d in cost if d <= args.full_depth)
    by_depth = {
        d: quality(args.second if d == args.full_depth else f"{args.depth_run}_d{d}", "dev")
        for d in depths
    }
    full = cost[args.full_depth]
    rows = []
    for r in np.arange(0, 1.0001, 0.1):
        chosen = top_share(p_dev, r)
        gate_q = routed(dev, chosen)
        random_q = (
            r * dev["with"].to_numpy() + (1 - r) * dev["without"].to_numpy()
        )  # its expectation
        oracle_q = routed(dev, top_share(dev["gain"].to_numpy(), r))
        # A fixed depth of the same mean cost: interpolate between the two nearest measured depths,
        # which is what randomly mixing those depths would give.
        target = r * full
        known = [0, *[cost[d] for d in depths]]
        curves = [dev["without"].to_numpy(), *[by_depth[d] for d in depths]]
        i = min(int(np.searchsorted(known, target, side="right")) - 1, len(known) - 2)
        w = (target - known[i]) / (known[i + 1] - known[i])
        shallow_q = (1 - w) * curves[i] + w * curves[i + 1]
        row = {"rerank_rate": r, "rerank_cpu_ms": target}
        for name, values in (
            ("gate", gate_q),
            ("random", random_q),
            ("shallow", shallow_q),
            ("oracle", oracle_q),
        ):
            ci = bootstrap(np.asarray(values, dtype=float), 2000)
            row |= {name: ci.value, f"{name}_lo": ci.lo, f"{name}_hi": ci.hi}
        for other, values in (("random", random_q), ("shallow", shallow_q)):
            c = compare(gate_q, values, 2000)
            row |= {
                f"gate_minus_{other}": c.delta,
                f"gate_minus_{other}_lo": c.lo,
                f"gate_minus_{other}_hi": c.hi,
                f"gate_minus_{other}_p": c.p,
            }
        rows.append(row)
    out = pd.DataFrame(rows)
    out.to_csv(RESULTS.parent / "gate_tradeoff_dev.csv", index=False)
    names = ("gate", "random", "shallow", "oracle", "gate_minus_random", "gate_minus_shallow")
    curve = {}
    for row in rows:
        for name in names:
            interval = f"95% CI {row[name + '_lo']:.4f} to {row[name + '_hi']:.4f}"
            context = f"{args.artifact}, dev, Protocol B {METRIC}, {interval}"
            curve[f"rate {row['rerank_rate']:.1f} {name}"] = row[name], "ndcg", context
    store.add_facts("gate_tradeoff", curve, commit, replace_topic=True)
    # Quality of exactly the points that the load-test sweep measures.
    study = {
        f"gate rate {r:.2f}": routed(dev, top_share(p_dev, r)).mean()
        for r in (0, 0.25, 0.5, 0.75, 1)
    } | {f"depth {d}": values.mean() for d, values in by_depth.items()}
    note = f"{args.artifact}, dev, Protocol B {METRIC}"
    points = {name: (float(v), "ndcg", note) for name, v in study.items()}
    store.add_facts("gate_study", points, commit, replace_topic=True)
    print(
        out[
            [
                "rerank_rate",
                "gate",
                "random",
                "shallow",
                "oracle",
                "gate_minus_random",
                "gate_minus_random_lo",
                "gate_minus_shallow",
                "gate_minus_shallow_lo",
            ]
        ]
        .round(4)
        .to_string()
    )


if __name__ == "__main__":
    main()
