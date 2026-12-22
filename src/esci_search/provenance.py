"""Records which commit, job and command produced a directory, and how a model wants its text."""

import hashlib
import json
import os
import sys
from pathlib import Path

from ranking_eval import git_commit


def info() -> dict[str, str]:
    job = os.environ.get("SLURM_JOB_ID", "local")
    return {"git_commit": git_commit(), "job": job, "command": " ".join(sys.argv)}


def stamp(out: Path, name: str = "producer.json") -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / name).write_text(json.dumps(info(), indent=1))


def text_settings(model: Path, fields: str, max_length: int) -> tuple[str, int]:
    """A model trained here is always run on the text it was trained on."""
    run = model / "run.json"
    if run.exists():
        trained = json.loads(run.read_text())
        return trained["fields"], trained["max_length"]
    return fields, max_length


def fingerprint(model: Path, *settings: object) -> str:
    digest = hashlib.sha256((model / "model.safetensors").read_bytes())
    digest.update(repr(settings).encode())
    return digest.hexdigest()
