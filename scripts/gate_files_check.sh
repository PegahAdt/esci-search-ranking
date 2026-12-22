#!/usr/bin/env bash
# The gate's own files may change only in a pull request that changes nothing else but docs and
# the tests of those files.
# usage: gate_files_check.sh < list-of-changed-files
set -euo pipefail
gate='^(ci/baseline\.json|scripts/gate[^/]*|packages/ranking-eval/src/|\.github/workflows/)'
files=$(cat)
if grep -qE "$gate" <<<"$files" && grep -vE "$gate|^docs/|^tests/test_gate|^packages/ranking-eval/tests/|^$" <<<"$files" | grep -q .; then
  echo "This change edits the regression gate or its baseline together with other files:"; echo "$files"
  echo "Put the gate change in its own pull request and say why."; exit 1
fi
echo "gate files: ok"
