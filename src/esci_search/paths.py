"""Where things live. Large files are under $ESCI_WORK, results are in the repo."""

import os
from pathlib import Path

REPO = Path(os.environ.get("ESCI_REPO", Path(__file__).resolve().parents[2]))
WORK = Path(os.environ.get("ESCI_WORK", REPO / "work"))
DATA = WORK / "data"
MODELS = WORK / "models"
RUNS = WORK / "runs"
RESULTS = REPO / "results" / "results.sqlite"
