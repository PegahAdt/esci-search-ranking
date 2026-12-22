#!/bin/bash
#SBATCH --job-name=esci-gpu --time=01:00:00 --gpus-per-node=h100:1 --cpus-per-task=6 --mem=60G
#SBATCH --output=%x-%j.out
# Run any project command on one H100:  sbatch --time=.. slurm/gpu.sh python -m esci_search.encode ...
set -eo pipefail
cd "${ESCI_SNAPSHOT:-$SLURM_SUBMIT_DIR}"
source scripts/env.sh
export TOKENIZERS_PARALLELISM=true
echo "job $SLURM_JOB_ID commit ${RANKING_EVAL_COMMIT:-live tree} cmd: $*"
nvidia-smi --query-gpu=name,driver_version --format=csv,noheader
"$@"
