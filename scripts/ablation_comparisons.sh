#!/usr/bin/env bash
# All exploratory comparisons between ablation arms on dev. Recording a run removes the comparisons
# that used it, so run this after the last recording.
set -euo pipefail
source "$(dirname "$0")/env.sh"; cd "$ESCI_REPO"
c() { ranking-eval compare "$1" "$2" --name "$3" --protocol "$4" --metric "${5:-ndcg@10}" >/dev/null; }
for p in A B; do
  c 4d/bm25 4d/in_batch "bm25 vs in-batch negatives" $p
  c 4d/self 4d/bm25 "self vs bm25 negatives" $p
  c 4d/bm25_subneg 4d/bm25 "Substitute as negative vs excluded" $p
  c 4d/bm25_weak 4d/bm25 "Substitute weak positive vs excluded" $p
  c 1/bm25_tuned 2/bge_zero_torch "tuned BM25 vs zero-shot dense" $p
  c 2/bge_zero 2/bge_zero_torch "served vs exact PyTorch, dense" $p
  c 3/bm25_minilm 3/bm25_minilm_torch "served vs PyTorch, reranker" $p
done
c 1/bm25_tuned 2/bge_zero_torch "tuned BM25 vs zero-shot dense" B ndcg@10_condensed
c 4f/self 2/bge_zero_torch "fused self vs zero-shot bi-encoder" B
c 4f/self 1/bm25_tuned "fused self vs tuned BM25" B
# Rerankers, at the served depth, each deciding the order alone (Protocol B) or on the pool (A).
for p in A B; do
  d=; [ $p = B ] && d=_d25
  c 5/teacher$d 5/teacher_title$d "text: title + brand vs title" $p
  c 5/teacher_bullets$d 5/teacher$d "text: + bullets vs title + brand" $p
  c 6/st6_labels_tinit$d 6/st6_labels_only$d "start from teacher vs public checkpoint" $p
  c 6/st6_logits$d 6/st6_labels_tinit$d "logit loss vs labels, same start" $p
  c 6/st6_ranking$d 6/st6_labels_tinit$d "ranking loss vs labels, same start" $p
  c 6/st6_both$d 6/st6_labels_tinit$d "both losses vs labels, same start" $p
  c 6/st6_both$d 6/st6_labels_only$d "both losses vs labels only" $p
  c 6/st6_cand$d 6/st6_both$d "unlabelled candidates vs judged only" $p
  c 6/st6_cand$d 6/st6_labels_only$d "unlabelled candidates vs labels only" $p
  c 6/st3_both$d 6/st3_labels_only$d "3 layers: both losses vs labels only" $p
  c 6/st6_both$d 6/st3_both$d "6 vs 3 layers" $p
done
