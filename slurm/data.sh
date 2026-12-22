#!/bin/bash
#SBATCH --job-name=esci-data --time=02:30:00 --cpus-per-task=8 --mem=48G
#SBATCH --output=%x-%j.out
set -eo pipefail
cd "${ESCI_SNAPSHOT:-$SLURM_SUBMIT_DIR}"
scripts/with_postgres.sh python -m esci_search.load_data "$@"
