#!/usr/bin/env bash
# The regression gate: measure base and head in one job, alternating so that noise hits both.
# usage: gate.sh BASE_DIR HEAD_DIR BASE_ASSETS HEAD_ASSETS OUT_DIR
# Each side runs its own code, assets and (if DIR/.venv exists) its own locked environment.
# The measuring code, metrics, queries, labels, thresholds and the committed baseline come from
# BASE, so a change cannot loosen the gate that judges it.
set -euo pipefail
base=$1 head=$2 base_assets=$3 head_assets=$4 out=$5
mkdir -p "$out"
measure() {  # side repeat extra-flags
  local side=$1 i=$2; shift 2
  local dir=${!side} assets_name="${side}_assets" py=python
  [ -x "$dir/.venv/bin/python" ] && py="$dir/.venv/bin/python"
  PYTHONPATH="$dir/src:$dir/packages/ranking-eval/src" "$py" "$base/scripts/gate_measure.py" --assets "${!assets_name}" --questions "$base_assets" --out "$out/$side$i.json" "$@"
}
export PYTHONPATH="$base/src:$base/packages/ranking-eval/src"  # the judge: always the base's code
rm -rf "$out/rankings"  # written by an earlier run of this script; a stage must not survive from it
for side in base head; do
  measure $side 0 --rankings "$out/rankings/$side"
  python "$base/scripts/gate_score.py" --rankings "$out/rankings/$side" --questions "$base_assets" --out "$out/${side}0.json"
done
for i in 1 2; do measure base "$i"; measure head "$i"; done
python "$base/scripts/gate_compare.py" --baseline "$base/ci/baseline.json" --base "$out"/base[0-2].json --head "$out"/head[0-2].json --comment "$out/comment.md"
