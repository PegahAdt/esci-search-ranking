"""Check everything the final run needs, without reading any split. Exit code 1 if not ready.

The final run may open the test split once, so a missing model or a setting that differs between
systems must be found before that. `scripts/final_systems.sh` runs this before every step.
"""

import argparse
import json
import subprocess
from pathlib import Path

import yaml
from ranking_eval import git_commit

from .config import model_path
from .engine import EngineConfig
from .frozen import LIST, MODELS, SEEDS, checksums, differences
from .paths import REPO, WORK

FIRST_STAGE = ("bm25_depth", "dense_depth", "ef_search", "rrf_k", "dense_weight")
FIRST_STAGE += ("rerank_max_length", "threads", "encoder_precision")
SHARED = (*FIRST_STAGE, "rerank_depth", "first_weight")


def settings(artifact: str) -> EngineConfig:
    text = (WORK / "serving" / artifact / "serving.yaml").read_text()
    return EngineConfig.model_validate(yaml.safe_load(text))


def missing() -> list[str]:
    found = []
    for artifact in ("v0_final", *(f"v2_s{s}" for s in SEEDS)):
        path = WORK / "serving" / artifact
        needed = ["serving.yaml", "product_ids.npy", "dense.faiss", "encoder/model.fp32.onnx"]
        needed += ["reranker/model.int8.onnx", "texts/tokens.npy", "bm25"]
        needed += ["gate.json"] if artifact != "v0_final" else []
        found += [f"missing {path / n}" for n in needed if not (path / n).exists()]
    for name in [f"{m}_s{s}" for m in MODELS for s in SEEDS]:
        if not (model_path(name) / "run.json").exists():
            found.append(f"missing model {name}")
    return found


def unequal(reference: EngineConfig, others: dict[str, EngineConfig]) -> list[str]:
    """The baseline artifact (v0) has its own depth and weight, everything else is shared."""
    return [
        f"{name}: {k} differs from v2_s0"
        for name, other in others.items()
        for k in (FIRST_STAGE if name.startswith("v0") else SHARED)
        if getattr(other, k) != getattr(reference, k)
    ]


def not_frozen(running: str, tagged: str) -> list[str]:
    """`running` is the commit of the code that runs, which in a job is not the repository's HEAD."""
    if not tagged:
        return ["there is no tag `freeze`"]
    return [] if running == tagged else [f"running {running}, but `freeze` is {tagged}"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", required=True)
    parser.add_argument("--step", required=True)
    args = parser.parse_args()
    found = missing()
    if not found:
        others = {a: settings(a) for a in ("v0_final", "v2_s1", "v2_s2")}
        found = unequal(settings("v2_s0"), others)
    if not found and args.split == "test":
        root = Path(__file__).resolve().parents[2]  # the code that runs: snapshot or repository
        tag = subprocess.run(
            ["git", "rev-parse", "--verify", "--quiet", "freeze^{commit}"],
            cwd=REPO, capture_output=True, text=True,
        ).stdout.strip()  # fmt: skip
        found = not_frozen(git_commit(), tag)
        if not (REPO / "docs" / "PREREGISTRATION.md").exists():
            found.append("docs/PREREGISTRATION.md is missing")
        found += differences(json.loads((root / LIST).read_text()), checksums())
        if args.step != "check":
            data = [WORK / "data" / f"test_{n}.parquet" for n in ("queries", "qrels")]
            found += [f"missing {p}: run load_data --export-test" for p in data if not p.exists()]
    if found:
        raise SystemExit("not ready:\n" + "\n".join(found))
    c = settings("v2_s0")
    # Read by final_systems.sh, so offline systems use exactly the served settings.
    print(f"DEPTH={c.rerank_depth} WEIGHT={c.first_weight} K={c.rrf_k}")


if __name__ == "__main__":
    main()
