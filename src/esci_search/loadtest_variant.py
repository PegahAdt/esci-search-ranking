"""Change a node-local copy of an artifact for one point of the load-test sweep.

r<share>: threshold at which that share of dev queries is reranked (the load test sends dev
queries). d<depth>: a fixed rerank depth. The artifact itself is never touched.
"""

import argparse
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from .gate import FEATURES, probability
from .paths import RUNS


def threshold_for(gate: dict, features: np.ndarray, share: float) -> float:
    p = np.sort([probability(gate, x) for x in features])[::-1]
    n = round(share * len(p))
    return 1.1 if n == 0 else float(p[n - 1])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("copy", type=Path)
    parser.add_argument("variant", nargs="?", default="")
    parser.add_argument("--first", default="gatefit_fused_s0", help="dev run with gate features")
    args = parser.parse_args()
    if args.source.resolve() == args.copy.resolve():
        raise SystemExit("refusing to change the artifact itself")
    for file in ("gate.json", "serving.yaml"):  # undo the previous point
        if (args.source / file).exists():
            shutil.copy(args.source / file, args.copy / file)
    kind, value = args.variant[:1], args.variant[1:]
    if kind == "r":
        info = pd.read_parquet(RUNS / args.first / "dev.info.parquet")
        gate = json.loads((args.copy / "gate.json").read_text())
        gate["threshold"] = threshold_for(gate, info[FEATURES].to_numpy(), float(value))
        (args.copy / "gate.json").write_text(json.dumps(gate))
        print("threshold", gate["threshold"])
    elif kind == "d":
        settings = yaml.safe_load((args.copy / "serving.yaml").read_text())
        settings["rerank_depth"] = int(value)
        (args.copy / "serving.yaml").write_text(yaml.safe_dump(settings))
        print("depth", value)
    elif args.variant:
        raise SystemExit(f"unknown variant {args.variant}")


if __name__ == "__main__":
    main()
