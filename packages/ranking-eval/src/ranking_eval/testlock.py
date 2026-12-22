"""The test split is refused unless the caller says --final, and every access is logged."""

import datetime as dt
import json
import os
import subprocess
from pathlib import Path


class TestSplitLocked(RuntimeError):
    __test__ = False  # not a pytest class


def git_commit(cwd: Path | None = None) -> str:
    """Current commit. Batch jobs that run from a snapshot pass theirs in RANKING_EVAL_COMMIT."""
    if "RANKING_EVAL_COMMIT" in os.environ:
        return os.environ["RANKING_EVAL_COMMIT"]

    def run(*args: str) -> str:
        try:
            done = subprocess.run(
                ["git", *args], cwd=cwd, capture_output=True, text=True, check=False
            )
        except FileNotFoundError:  # no git installed
            return ""
        return done.stdout.strip()

    commit = run("rev-parse", "HEAD") or "unknown"
    # Results change with every evaluation, so they do not make the code "dirty".
    dirty = run(
        "status", "--porcelain", "--untracked-files=no", "--", ":/", ":(top,exclude)results"
    )
    return commit + ("-dirty" if dirty else "")


def guard(split: str, *, final: bool, reason: str, log: Path) -> None:
    """Call before reading labels or running any system on `split`."""
    if split != "test":
        return
    if not final:
        raise TestSplitLocked("the test split is locked; it needs --final and a reason")
    if not reason.strip():
        raise TestSplitLocked("--final needs a non-empty --reason")
    entry = {
        "date": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
        "commit": git_commit(),
        "reason": reason,
    }
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a") as handle:
        handle.write(json.dumps(entry) + "\n")
