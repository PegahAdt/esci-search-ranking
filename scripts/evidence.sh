#!/usr/bin/env bash
# Write docs/evidence/phase-N.md from real command output.  usage: evidence.sh N "command" ["command" ...]
set -uo pipefail
source "$(dirname "$0")/env.sh"; cd "$ESCI_REPO"
n=$1; shift
{ echo "# Phase $n evidence"; echo; echo "Commit $(git rev-parse --short HEAD), $(date -u +%F)."
  for c in "$@"; do echo; echo "## \`$c\`"; echo; case $c in *table*|*report*|*tables*) bash -c "$c" 2>&1;; *) echo '```'; bash -c "$c" 2>&1; echo '```';; esac; done; } > "docs/evidence/phase-$n.md"
