#!/usr/bin/env bash
# Every test, one process per file, in parallel. Fails if any file fails.
#   scripts/submit.sh cpu --time=00:15:00 -- scripts/run_tests.sh
set -uo pipefail
source "$(dirname "$0")/env.sh"; cd "$ESCI_REPO"
export OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
find tests packages/ranking-eval/tests -name 'test_*.py' | sort \
  | xargs -P "${SLURM_CPUS_PER_TASK:-4}" -I{} sh -c 'python -m pytest -q -p no:cacheprovider {} > "${TMPDIR:-/tmp}/$(basename {}).log" 2>&1; code=$?; echo "$code {} $(tail -n 1 "${TMPDIR:-/tmp}/$(basename {}).log")"; [ $code = 0 ] || cat "${TMPDIR:-/tmp}/$(basename {}).log"; exit $code'
