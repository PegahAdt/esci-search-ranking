"""Checksums of every model and served file of the final run, so that `freeze` covers them too.

`python -m esci_search.frozen` writes configs/frozen.json. The preflight check compares.
"""

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .config import model_path
from .paths import REPO, WORK

SEEDS = (0, 1, 2)
ARTIFACTS = ("v0_final", *(f"v2_s{s}" for s in SEEDS))
# Teacher, served student, control without any teacher, and the pair that isolates its scores.
MODELS = ("teacher_bullets", "st6_cand", "st6_labels_only", "st6_labels_tinit", "st6_both")
LIST = Path("configs") / "frozen.json"


def files() -> dict[str, Path]:
    out = {}
    folders = [("serving/" + a, WORK / "serving" / a) for a in ARTIFACTS]
    folders += [(f"model/{m}_s{s}", model_path(f"{m}_s{s}")) for m in MODELS for s in SEEDS]
    folders.append(("indices/bm25_default", WORK / "indices" / "bm25_default"))
    for label, folder in folders:
        for path in sorted(p for p in folder.rglob("*") if p.is_file()):
            out[f"{label}/{path.relative_to(folder).as_posix()}"] = path
    return out


def digest(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def checksums() -> dict[str, str]:
    found = files()
    with ThreadPoolExecutor(8) as pool:
        return dict(zip(found, pool.map(digest, found.values()), strict=True))


def differences(want: dict[str, str], got: dict[str, str]) -> list[str]:
    return [f"changed since the freeze: {n}" for n in sorted(want.keys() | got.keys()) if want.get(n) != got.get(n)]  # fmt: skip


if __name__ == "__main__":
    sums = checksums()
    (REPO / LIST).write_text(json.dumps(sums, indent=1) + "\n")
    print(REPO / LIST, len(sums), "files")
