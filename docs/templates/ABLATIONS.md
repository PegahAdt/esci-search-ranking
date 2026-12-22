# Ablations on dev

All numbers are on dev and are generated from the results store. Each cell is the seed-averaged value with a 95% bootstrap interval over queries. Two arms whose difference lies inside the seed spread are reported as no effect. Arms were compared, and settings chosen, on this same split, so the winners look slightly better here than they are. Test decides.

Unless a row says "served", these are PyTorch models with exact search, not the INT8 and HNSW artifacts that are served. The served systems are compared in `REPORT.md`.

## Negatives and the Substitute label (bi-encoder alone)

Protocol A, judged pool:

{{table dev|A|ndcg@10,ndcg_full|0/random,1/bm25_tuned,2/bge_zero_torch,4d/in_batch,4d/bm25,4d/self,4d/bm25_weak,4d/bm25_subneg}}

Protocol B, full corpus:

{{table dev|B|ndcg@10,ndcg@10_condensed,recall@200,irrelevant@5,unjudged@10|2/bge_zero_torch,4d/in_batch,4d/bm25,4d/self,4d/bm25_weak,4d/bm25_subneg}}

- `in_batch`: other queries' products are the only negatives.
- `bm25`: plus mined negatives from BM25. Substitutes are left out.
- `self`: like `bm25`, but trained again from scratch with negatives also mined by the `bm25` model.
- `bm25_weak`: Substitutes are weak positives. `bm25_subneg`: Substitutes are negatives.

Of 50 unlabelled mined negatives, a check of the titles found {{fact mined_negatives|clearly relevant share|.0%}} clearly relevant, and {{fact mined_negatives|clearly relevant or borderline share|.0%}} when borderline cases count ({{context mined_negatives|clearly relevant share}}).

## Fused with BM25 (system 4)

{{table dev|B|ndcg@10,ndcg@10_condensed,recall@200,irrelevant@5,unjudged@10|1/bm25_tuned,4f/in_batch,4f/bm25,4f/self,4f/bm25_weak,4f/bm25_subneg}}

## Teacher and product text (system 5)

Protocol A, the reranker alone:

{{table dev|A|ndcg@10,ndcg_full,irrelevant@5|0/random,5/teacher_title,5/teacher,5/teacher_bullets}}

Protocol B, depth 25, the reranker alone decides the order of the top 25:

{{table dev|B|ndcg@10,ndcg@10_condensed,irrelevant@5,unjudged@10|5/teacher_title_d25,5/teacher_d25,5/teacher_bullets_d25}}

- `teacher_title`: title only, 64 tokens. `teacher`: title and brand, 80 tokens. `teacher_bullets`: title, brand and bullet points, 256 tokens.

## Distillation and student size (system 6)

All students read title and brand at 80 tokens. Protocol A, the reranker alone:

{{table dev|A|ndcg@10,ndcg_full,irrelevant@5|0/random,5/teacher_bullets,6/st6_labels_only,6/st6_labels_tinit,6/st6_logits,6/st6_ranking,6/st6_both,6/st6_cand,6/st3_labels_only,6/st3_both,6/st3_cand}}

Protocol B, depth 25, the reranker alone decides the order of the top 25. The first row is the same list without reranking:

{{table dev|B|ndcg@10,ndcg@10_condensed,irrelevant@5,unjudged@10|4f/self,5/teacher_bullets_d25,6/st6_labels_only_d25,6/st6_labels_tinit_d25,6/st6_logits_d25,6/st6_ranking_d25,6/st6_both_d25,6/st6_cand_d25,6/st3_labels_only_d25,6/st3_both_d25,6/st3_cand_d25}}

- `labels_only`: no teacher anywhere. `labels_tinit`: starts from the teacher's layers, never sees its scores.
- `logits`, `ranking`, `both`: which teacher losses are added to the label loss.
- `cand`: `both`, plus unlabelled first-stage candidates scored by the teacher. This arm was added after the others had been seen on dev (D23).
- `st6` keeps half of the teacher's layers, `st3` a quarter.

## Rerank depth

The first-stage order has weight 0 (the reranker alone decides) or 1 (the served setting, `_w1`).

Teacher:

{{table dev|B|ndcg@10,ndcg@10_condensed,irrelevant@5,unjudged@10|5/teacher_bullets_d10,5/teacher_bullets_d25,5/teacher_bullets,5/teacher_bullets_d100,5/teacher_bullets_d10_w1,5/teacher_bullets_d25_w1,5/teacher_bullets_w1,5/teacher_bullets_d100_w1}}

Student:

{{table dev|B|ndcg@10,ndcg@10_condensed,irrelevant@5,unjudged@10|6/st6_cand_d10,6/st6_cand_d25,6/st6_cand,6/st6_cand_d100,6/st6_cand_d10_w1,6/st6_cand_d25_w1,6/st6_cand_w1,6/st6_cand_d100_w1}}

A row without `_d` has depth 50.

## Comparisons

{{comparisons dev}}
