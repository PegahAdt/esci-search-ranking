#!/usr/bin/env bash
# Run and record the final systems 0-7 on one split. The same script serves dev and, once, test.
#   final_systems.sh engines SPLIT [REASON]   CPU: random, BM25, and every served artifact
#   final_systems.sh teacher SPLIT [REASON]   GPU: PyTorch rerankers on system 4's own candidates:
#                                             the teacher (system 5), student and labels-only control
#   final_systems.sh record  SPLIT [REASON]   CPU: metrics, comparisons, slices
# Artifacts: v0_final (systems 1-3) and v2_s0..2 (systems 4, 6, 7; seed = whole chain, D21).
set -euo pipefail
source "$(dirname "$0")/env.sh"
here=$(cd "$(dirname "$0")" && pwd)
TEACHER=teacher_bullets STUDENT=st6_cand CONTROL=st6_labels_only TINIT=st6_labels_tinit BOTH=st6_both
step=$1 split=$2 reason=${3:-}
flags=(); [ "$split" = test ] && flags=(--final --reason "$reason")
run() { python -m "esci_search.$1" "${@:2}" "${flags[@]}"; }
# Prints DEPTH=.. WEIGHT=.. K=.. from the served artifact, so systems 5 to 7 share one setting.
ready=$(python -m esci_search.preflight --split "$split" --step "$step")
eval "$ready"; echo "$ready"
case $step in
check) ;;
engines)
  run slices --split "$split"
  run run_bm25 run --name bm25_default --split "$split"
  for system in bm25 dense bm25_ce; do run run_engine v0_final --system $system --name "final_v0_$system" --split "$split"; done
  run run_engine v0_final --system bm25_ce --rerank-depth 100 --name final_v0_bm25_ce_d100 --split "$split"
  run random_baseline --candidates final_v0_bm25 --split "$split"
  for s in 0 1 2; do for system in fused fused_ce gated dense; do
    run run_engine "v2_s$s" --system $system --name "final_v2_${system}_s$s" --split "$split"
  done; done ;;
teacher)
  for s in 0 1 2; do
    run score_ce --model "${TEACHER}_s$s" --model "${STUDENT}_s$s" --model "${CONTROL}_s$s" --model "${TINIT}_s$s" --model "${BOTH}_s$s" \
      --candidates "final_v2_fused_s$s" --split "$split" --depth "$DEPTH"
  done ;;
record)
  cd "$ESCI_REPO"
  if [ "$split" = test ]; then ranking-eval load-queries "$ESCI_WORK/data/test_slices.parquet" --split test "${flags[@]}"; fi
  served="served: ONNX, INT8 reranker, HNSW-fp16"
  rec() { "$here/record.sh" "$1" "$2" "$3" "$4" "$5" "$split" "A B" "${flags[@]}" >/dev/null; }
  for s in 0 1 2; do
    for pair in "$TEACHER teacher" "$STUDENT student_torch" "$CONTROL control_torch" "$TINIT tinit_torch" "$BOTH both_torch"; do
      read -r model name <<<"$pair"
      run compose rerank --first "final_v2_fused_s$s" --scores "ce_${model}_s${s}__final_v2_fused_s$s" \
        --depth "$DEPTH" --first-weight "$WEIGHT" --k "$K" --name "final_${name}_s$s" --split "$split"
    done
    # Two names for system 0, because its candidate sets differ between the protocols.
    "$here/record.sh" "random_s$s" 0 random "random order" "$s" "$split" A "${flags[@]}" >/dev/null
    "$here/record.sh" "random_s$s" 0 bm25_top50_shuffled "random order of BM25 top 50" "$s" "$split" B "${flags[@]}" >/dev/null
    rec "final_v2_dense_s$s" 4b dense_finetuned "$served" "$s"
    rec "final_v2_fused_s$s" 4 fused "$served" "$s"
    rec "final_teacher_s$s" 5 fused_teacher "system 4 served, reranker in PyTorch" "$s"
    rec "final_student_torch_s$s" 6t fused_student_torch "system 4 served, reranker in PyTorch" "$s"
    rec "final_control_torch_s$s" 6c labels_only_torch "system 4 served, reranker in PyTorch" "$s"
    rec "final_tinit_torch_s$s" 6c labels_tinit_torch "system 4 served, reranker in PyTorch" "$s"
    rec "final_both_torch_s$s" 6t both_losses_torch "system 4 served, reranker in PyTorch" "$s"
    rec "final_v2_fused_ce_s$s" 6 fused_student "$served" "$s"
    rec "final_v2_gated_s$s" 7 gated_student "$served" "$s"
  done
  rec bm25_default 1 bm25_default "bm25s index" 0
  rec final_v0_bm25 1 bm25_tuned "bm25s index" 0
  rec final_v0_dense 2 bge_zero "$served" 0
  rec final_v0_bm25_ce 3 bm25_minilm_tuned "$served" 0
  rec final_v0_bm25_ce_d100 3 bm25_minilm_d100 "$served" 0
  compare() { ranking-eval compare "$1" "$2" --name "$3" --kind "$4" --protocol "$5" --metric "$6" --split "$split" "${flags[@]}" "${@:7}" >/dev/null; }
  s1=1/bm25_tuned s2=2/bge_zero s3=3/bm25_minilm_tuned s4=4/fused s5=5/fused_teacher s6=6/fused_student s7=7/gated_student
  # Fixed in the brief before any result: B nDCG@10, with slices.
  compare $s7 $s3 "7 vs 3" primary B ndcg@10 --slices
  compare $s6 $s5 "6 vs 5" primary B ndcg@10 --slices
  compare $s7 $s6 "7 vs 6" primary B ndcg@10 --slices
  compare $s4 $s2 "4 vs 2" primary B ndcg@10 --slices
  # Exploratory: the same pairs in Protocol A and on the harm metric, and neighbouring systems.
  for pair in "$s7 $s3 7 vs 3" "$s6 $s3 6 vs 3" "$s6 $s5 6 vs 5" "$s7 $s6 7 vs 6" "$s4 $s2 4 vs 2" "$s4 $s1 4 vs 1" "$s3 $s1 3 vs 1" "$s6 $s4 6 vs 4"; do
    read -r a b name <<<"$pair"
    compare $a $b "$name" exploratory A ndcg@10
    compare $a $b "$name" exploratory B irrelevant@5
    compare $a $b "$name" exploratory B ndcg@10_condensed
  done
  # Did the teacher help? All in PyTorch, same size, text and candidates. The first pair compares whole
  # recipes: the control starts from the public checkpoint, sees labelled products only and trains for
  # fewer steps. The second pair differs in the teacher's scores alone: same start, data and steps.
  for protocol in A B; do
    compare 6t/fused_student_torch 6c/labels_only_torch "distillation recipe vs labels only" exploratory $protocol ndcg@10
    compare 6t/both_losses_torch 6c/labels_tinit_torch "teacher scores vs labels, same start" exploratory $protocol ndcg@10
  done
  compare $s6 6t/fused_student_torch "served vs PyTorch, student" exploratory B ndcg@10
  for pair in "$s6 $s3 6 vs 3" "$s6 3/bm25_minilm_d100 6 vs 3 at depth 100" "$s4 $s1 4 vs 1" "$s3 $s1 3 vs 1" "$s6 $s4 6 vs 4" "4b/dense_finetuned $s2 4b vs 2" "$s7 3/bm25_minilm_d100 7 vs 3 at depth 100"; do
    read -r a b name <<<"$pair"; compare $a $b "$name" exploratory B ndcg@10
  done ;;
esac
