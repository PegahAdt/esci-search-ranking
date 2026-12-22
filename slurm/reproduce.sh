#!/bin/bash
#SBATCH --constraint=turin
#SBATCH --job-name=esci-repro --time=01:00:00 --cpus-per-task=8 --mem=48000M
#SBATCH --output=%x-%j.out
# Fresh clone of the repository, clean container, one row reproduced. usage: reproduce.sh COMMIT
set -eo pipefail
module load podman/5.7.1
start=$(date +%s)
git clone -q "${ESCI_REPO:-$SLURM_SUBMIT_DIR}" "$SLURM_TMPDIR/clone"
git -C "$SLURM_TMPDIR/clone" checkout -q "$1"
P="podman --root $SLURM_TMPDIR/pr --runroot $SLURM_TMPDIR/prr --storage-driver overlay --storage-opt overlay.ignore_chown_errors=true"
$P build -q -t repro -f "$SLURM_TMPDIR/clone/deploy/reproduce.Containerfile" "$SLURM_TMPDIR/clone"
$P run --rm --userns=keep-id -e RANKING_EVAL_COMMIT="$1" -v "$SLURM_TMPDIR/clone:/src:ro" localhost/repro bash /src/scripts/reproduce.sh /src
echo "wall clock, clone to result: $(( $(date +%s) - start ))s"
