#!/usr/bin/env bash
# Build and record rerankings on dev from stored cross-encoder scores (see score_ce.py).
# usage: rerank_arms.sh FIRST_STAGE_RUN SYSTEM "DEPTHS" MODEL_ARM...      (all three seeds, if scored)
# Depth 50 is stored under the arm's name, other depths as ARM_d<depth>.
# FIRST_WEIGHT=w keeps part of the first-stage order (rerank_head) and adds _w<w> to the variant.
set -euo pipefail
source "$(dirname "$0")/env.sh"
export OMP_NUM_THREADS=1
first=$1 system=$2 depths=$3; shift 3
weight=${FIRST_WEIGHT:-0}; tag=; [ "$weight" != 0 ] && tag=_w$weight
jobs=()
for arm in "$@"; do for s in 0 1 2; do
  [ -f "$ESCI_WORK/runs/ce_${arm}_s${s}__$first/dev.B.parquet" ] || continue
  for d in $depths; do jobs+=("$arm $s $d"); done
done; done
printf '%s\n' "${jobs[@]}" | FIRST=$first WEIGHT=$weight TAG=$tag xargs -P 8 -L 1 sh -c 'python -m esci_search.compose rerank --first "$FIRST" --scores "ce_$0_s$1__$FIRST" --depth "$2" --first-weight "$WEIGHT" --k 20 --name "rr_$0_s$1_d$2$TAG" --split dev'
for job in "${jobs[@]}"; do  # one writer at a time: the store is SQLite
  read -r arm s d <<<"$job"
  variant=$arm$tag; protocols="A B"
  # Protocol A reranks the whole pool, so depth changes nothing there.
  [ "$d" != 50 ] && variant=${arm}_d$d$tag && protocols=B
  scripts/record.sh "rr_${arm}_s${s}_d$d$tag" "$system" "$variant" "PyTorch, depth $d${tag:+, first-stage weight $weight}" "$s" dev "$protocols" >/dev/null
done
