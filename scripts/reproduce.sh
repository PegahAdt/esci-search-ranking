#!/usr/bin/env bash
# Reproduce one row from nothing: system 1 (tuned BM25), dev split, Protocol B, nDCG@10.
# Runs inside deploy/reproduce.Containerfile on a fresh clone mounted read-only at $1:
# download ESCI, load it into PostgreSQL with the integrity and leakage checks, export the splits,
# build the BM25 index with the committed settings, rank, evaluate into an empty results store and
# compare with the value committed in results/results.sqlite.
set -euo pipefail
clone=${1:-/src}
export HOME=${HOME_OVERRIDE:-/tmp/home}; mkdir -p "$HOME"
start=$(date +%s); step() { echo "[$(( $(date +%s) - start ))s] $*"; }
cp -r "$clone" "$HOME/repo"; cd "$HOME/repo"
export ESCI_REPO=$PWD ESCI_WORK=$HOME/work
source scripts/env.sh
step "environment from uv.lock"; uv sync --locked --no-dev --group data --quiet
step "download ESCI"
export SSL_CERT_FILE=$(uv run --quiet --no-project --with certifi python -c "import certifi; print(certifi.where())")
mkdir -p "$ESCI_WORK/data/raw"
for f in shopping_queries_dataset_products.parquet shopping_queries_dataset_examples.parquet shopping_queries_dataset_sources.csv; do
  # Large files live in Git LFS and are served from the media host; small ones from raw.
  case $f in *.parquet) url=https://media.githubusercontent.com/media/amazon-science/esci-data/main/shopping_queries_dataset/$f ;;
             *) url=https://raw.githubusercontent.com/amazon-science/esci-data/main/shopping_queries_dataset/$f ;; esac
  python scripts/fetch.py "$url" "$ESCI_WORK/data/raw/$f"
done
step "PostgreSQL: load, split, check, export"; scripts/with_postgres.sh python -m esci_search.load_data >/dev/null
step "slices"; python -m esci_search.slices --split dev >/dev/null
read -r fields k1 b < <(python -c 'import yaml; c = yaml.safe_load(open("configs/bm25_tuned.yaml")); print(c["fields"], c["k1"], c["b"])')
step "BM25 index: $fields, k1=$k1, b=$b"; python -m esci_search.run_bm25 build --name bm25_tuned --fields "$fields" --k1 "$k1" --b "$b"
step "rank dev"; python -m esci_search.run_bm25 run --name bm25_tuned --split dev
step "evaluate into an empty store"
store=(--store "$ESCI_WORK/fresh.sqlite" --access-log "$ESCI_WORK/access.jsonl")
ranking-eval "${store[@]}" load-queries "$ESCI_WORK/data/dev_slices.parquet"
ranking-eval "${store[@]}" evaluate "$ESCI_WORK/runs/bm25_tuned/dev.B.parquet" --qrels "$ESCI_WORK/data/dev_qrels.parquet" \
  --protocol B --system 1 --variant bm25_tuned --artifact reproduction >/dev/null
python - "$ESCI_WORK/fresh.sqlite" "$clone/results/results.sqlite" <<'PY'
import sqlite3, sys
query = ("SELECT m.value, m.lo, m.hi FROM runs r JOIN metrics m USING (run_id) WHERE r.active = 1 AND r.system = '1'"
         " AND r.variant = 'bm25_tuned' AND r.split = 'dev' AND r.protocol = 'B' AND m.metric = 'ndcg@10' AND m.slice = 'all'")
new, old = (sqlite3.connect(f"file:{p}?mode=ro", uri=True).execute(query).fetchone() for p in sys.argv[1:])
print(f"reproduced {new[0]:.4f} [{new[1]:.4f}, {new[2]:.4f}], committed {old[0]:.4f} [{old[1]:.4f}, {old[2]:.4f}]")
sys.exit(0 if all(abs(a - b) < 5e-5 for a, b in zip(new, old)) else "MISMATCH")
PY
step "done"
