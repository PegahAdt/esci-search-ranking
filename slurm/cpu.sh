#!/bin/bash
#SBATCH --constraint=turin
#SBATCH --job-name=esci-cpu --time=02:55:00 --cpus-per-task=8 --mem=65000M
#SBATCH --output=%x-%j.out
# Run any project command on a CPU node:  sbatch slurm/cpu.sh python -m esci_search.slices ...
set -eo pipefail
cd "${ESCI_SNAPSHOT:-$SLURM_SUBMIT_DIR}"
source scripts/env.sh
echo "job $SLURM_JOB_ID commit ${RANKING_EVAL_COMMIT:-live tree} cmd: $*"
"$@"
