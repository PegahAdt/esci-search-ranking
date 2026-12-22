#!/usr/bin/env bash
# Fuse every finished bi-encoder arm with tuned BM25, record all of them on dev. Fusion settings: D20.
set -euo pipefail
source "$(dirname "$0")/env.sh"
export OMP_NUM_THREADS=1
arms=(); for d in "$ESCI_WORK"/runs/bi_*_s[0-9]; do [ -f "$d/dev.B.parquet" ] && arms+=("$(basename "$d")"); done
printf '%s\n' "${arms[@]}" | xargs -P 8 -I{} sh -c 'python -m esci_search.compose fuse --sparse bm25_tuned --dense {} --k 20 --dense-weight 2 --name fused_rrf_$(echo {} | cut -c4-) --split dev'
for a in "${arms[@]}"; do  # one writer at a time: the store is SQLite
  s=${a##*_s}; v=${a#bi_}; v=${v%_s*}; [ "$v" = inbatch ] && v=in_batch
  scripts/record.sh "$a" 4d "$v" "PyTorch, exact search" "$s" >/dev/null
  scripts/record.sh "fused_rrf_${a#bi_}" 4f "$v" "PyTorch, exact search, RRF" "$s" >/dev/null
done
