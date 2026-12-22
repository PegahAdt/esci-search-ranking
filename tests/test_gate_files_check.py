import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "scripts" / "gate_files_check.sh"


@pytest.mark.parametrize(
    ("files", "allowed"),
    [
        (["src/esci_search/engine.py", "tests/test_core.py"], True),
        (["ci/baseline.json", "docs/DECISIONS.md"], True),
        (["scripts/gate_score.py", "tests/test_gate_compare.py"], True),
        (
            [
                "packages/ranking-eval/src/ranking_eval/store.py",
                "packages/ranking-eval/tests/test_store.py",
            ],
            True,
        ),
        (["ci/baseline.json", "src/esci_search/engine.py"], False),
        (["scripts/gate_compare.py", "src/esci_search/engine.py"], False),
        (["packages/ranking-eval/src/ranking_eval/metrics.py", "configs/x.yaml"], False),
        ([".github/workflows/ci.yml", "src/esci_search/engine.py"], False),
    ],
)
def test_gate_files_change_alone(files, allowed):
    done = subprocess.run(["bash", SCRIPT], input="\n".join(files), text=True, capture_output=True)
    assert (done.returncode == 0) is allowed, done.stdout
