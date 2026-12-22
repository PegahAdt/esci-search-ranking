#!/usr/bin/env bash
# Turn the trained models of one seed into the served artifact v2_s<seed>, gate included.
#   build_v2.sh artifact SEED STUDENT   export the student to INT8 and assemble the directory
#   build_v2.sh runs SEED               engine runs the gate learns from (policy) and is studied on (dev)
#   build_v2.sh cost                    CPU time per rerank depth, seed 0
#   build_v2.sh gate SEED               fit the gate; seed 0 also stores the trade-off study
set -euo pipefail
source "$(dirname "$0")/env.sh"
step=$1 s=${2:-0}
name=v2_s$s
case $step in
artifact)
  python -m esci_search.export_onnx cross "$3_s$s" "$ESCI_WORK/onnx/$3_s$s"
  python -m esci_search.build_artifact "$name" --bm25 bm25_tuned --dense-index "bi_self_s$s-fp16-m48-c400" \
    --encoder "bi_self_s$s" --reranker "$3_s$s" --settings "$(cat configs/serving_v2.json)" ;;
runs)
  for system in fused fused_ce; do
    python -m esci_search.run_engine "$name" --system $system --name "gatefit_${system}_s$s" --split policy --split dev
  done
  if [ "$s" = 0 ]; then
    for d in 5 10 15 20; do python -m esci_search.run_engine "$name" --system fused_ce --rerank-depth $d --name "gatefit_s0_d$d" --split dev; done
    python -m esci_search.run_engine "$name" --system fused_ce --first-weight 0 --name plain_logits_s0 --split policy --split dev
  fi ;;
cost) python -m esci_search.bench_depth v2_s0 --out "$ESCI_WORK/runs/rerank_cost.json" --depths 5 10 15 20 25 50 ;;
gate)
  extra=(); [ "$s" != 0 ] && extra=(--quiet)
  python -m esci_search.train_gate --artifact "$name" --first "gatefit_fused_s$s" --second "gatefit_fused_ce_s$s" --depth-run gatefit_s0 \
    --cost "$ESCI_WORK/runs/rerank_cost.json" --full-depth 25 --out "$ESCI_WORK/serving/$name/gate.json" "${extra[@]}"
  if [ "$s" = 0 ]; then python -m esci_search.calibrate --run plain_logits_s0; fi ;;
esac
