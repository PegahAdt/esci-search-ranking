"""Turn reranker logits into P(Exact), fitted on `policy` only.

Both maps are monotonic, so they change the probabilities and not the ranking (isotonic
regression can create ties, never swaps).
"""

import argparse
import json

import numpy as np
import pandas as pd
from ranking_eval import Store, bootstrap, git_commit
from scipy.optimize import minimize_scalar
from scipy.special import expit
from sklearn.isotonic import IsotonicRegression
from sklearn.model_selection import GroupKFold

from .data import load_split
from .paths import RESULTS, RUNS


def fit_temperature(logits: np.ndarray, y: np.ndarray) -> float:
    """The T that minimises log loss of sigmoid(logit / T)."""

    def loss(log_t: float) -> float:
        z = logits / np.exp(log_t)
        return float(np.mean(np.logaddexp(0, z) - y * z))

    return float(np.exp(minimize_scalar(loss, bounds=(-3, 4), method="bounded").x))


def ece(p: np.ndarray, y: np.ndarray, bins: int = 15) -> float:
    """Expected calibration error: average gap between predicted and observed rate, equal-size bins."""
    parts = np.array_split(np.argsort(p, kind="stable"), bins)
    return float(sum(len(i) * abs(p[i].mean() - y[i].mean()) for i in parts if len(i)) / len(p))


def ece_interval(
    p: np.ndarray, y: np.ndarray, groups: np.ndarray, resamples: int = 500
) -> tuple[float, float]:
    """95% percentile bootstrap over queries. ECE is biased upwards, and more so when resampled."""
    rng, rows = np.random.default_rng(0), list(pd.Series(groups).groupby(groups).indices.values())
    draws = []
    for _ in range(resamples):
        i = np.concatenate([rows[j] for j in rng.integers(0, len(rows), len(rows))])
        draws.append(ece(p[i], y[i]))
    lo, hi = np.quantile(draws, [0.025, 0.975])
    return float(lo), float(hi)


def cross_fitted(
    logits: np.ndarray, y: np.ndarray, groups: np.ndarray, folds: int = 5
) -> dict[str, np.ndarray]:
    """Out-of-fold probabilities. Folds are by query, so no query helps to calibrate itself."""
    out = {name: np.empty(len(y)) for name in ("uncalibrated", "temperature", "isotonic")}
    out["uncalibrated"] = expit(logits)
    for fit, held in GroupKFold(folds).split(logits, y, groups):
        out["temperature"][held] = expit(logits[held] / fit_temperature(logits[fit], y[fit]))
        iso = IsotonicRegression(y_min=0, y_max=1, out_of_bounds="clip").fit(logits[fit], y[fit])
        out["isotonic"][held] = iso.predict(logits[held])
    return out


def load(run: str, split: str) -> pd.DataFrame:
    _, qrels = load_split(split)
    scored = pd.read_parquet(RUNS / run / f"{split}.A.parquet")
    frame = scored.merge(qrels, on=["query_id", "product_id"], validate="one_to_one")
    return frame.assign(y=(frame["label"] == "E").astype(float))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--run",
        required=True,
        help="served run whose protocol A scores are reranker logits (run_engine --first-weight 0)",
    )
    args = parser.parse_args()
    store, commit = Store(RESULTS), git_commit()
    policy, dev = load(args.run, "policy"), load(args.run, "dev")
    x, y = policy["score"].to_numpy(), policy["y"].to_numpy()
    fitted = {
        "policy, cross-fitted": (policy, cross_fitted(x, y, policy["query_id"].to_numpy())),
    }
    temperature = fit_temperature(x, y)
    iso = IsotonicRegression(y_min=0, y_max=1, out_of_bounds="clip").fit(x, y)
    z = dev["score"].to_numpy()
    fitted["dev, fitted on policy"] = (
        dev,
        {
            "uncalibrated": expit(z),
            "temperature": expit(z / temperature),
            "isotonic": iso.predict(z),
        },
    )
    curves = []
    facts = {"temperature": (temperature, "ratio", "fitted on all of policy")}
    for where, (frame, methods) in fitted.items():
        truth = frame["y"].to_numpy()
        for method, p in methods.items():
            by_query = pd.Series((p - truth) ** 2).groupby(frame["query_id"].to_numpy()).mean()
            brier = bootstrap(by_query.to_numpy(), 2000)
            context = f"{args.run}, judged pool, {where}"
            lo, hi = ece_interval(p, truth, frame["query_id"].to_numpy())
            spread = f"{context}, 95% CI {lo:.4f} to {hi:.4f}"
            interval = f"{context}; mean over queries, 95% CI {brier.lo:.4f} to {brier.hi:.4f}"
            facts |= {
                f"{where} | {method} | ECE": (ece(p, truth), "share", spread),
                f"{where} | {method} | Brier": (brier.value, "score", interval),
            }
            for i, part in enumerate(np.array_split(np.argsort(p, kind="stable"), 15)):
                curves.append(
                    {
                        "where": where,
                        "method": method,
                        "bin": i,
                        "predicted": p[part].mean(),
                        "observed": truth[part].mean(),
                        "n": len(part),
                    }
                )
            print(
                where,
                method,
                "ECE",
                round(ece(p, truth), 4),
                "Brier",
                round(brier.value, 4),
            )
    store.add_facts("calibration", facts, commit, replace_topic=True)
    pd.DataFrame(curves).to_csv(RESULTS.parent / "reliability.csv", index=False)
    (RUNS / args.run / "calibration.json").write_text(json.dumps({"temperature": temperature}))


if __name__ == "__main__":
    main()
