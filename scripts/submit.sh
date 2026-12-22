#!/usr/bin/env bash
# Submit a job that runs from a snapshot of the current commit, so edits made while it waits in
# the queue cannot change it.   usage: submit.sh {cpu|gpu} [sbatch options] -- command...
set -euo pipefail
source "$(dirname "$0")/env.sh"
cd "$ESCI_REPO"
kind=$1; shift
options=()
while [ "$1" != "--" ]; do options+=("$1"); shift; done
shift
if [ -n "$(git status --porcelain -- . ':!results')" ]; then echo "commit first" >&2; exit 1; fi
commit=$(git rev-parse HEAD)
snapshot="$ESCI_WORK/snapshots/$commit"
if [ ! -d "$snapshot" ]; then
  mkdir -p "$snapshot.tmp" && git archive "$commit" src packages configs scripts sql slurm loadtest | tar -x -C "$snapshot.tmp"
  mv "$snapshot.tmp" "$snapshot"
fi
mkdir -p "$ESCI_WORK/runs"
sbatch --parsable --output="$ESCI_WORK/runs/%x-%j.out" "${options[@]}" --chdir="$snapshot" --export="ALL,RANKING_EVAL_COMMIT=$commit,ESCI_SNAPSHOT=$snapshot" \
  "$snapshot/slurm/$kind.sh" "$@" 2>/dev/null
