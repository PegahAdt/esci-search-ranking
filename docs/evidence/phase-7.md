# Phase 7 evidence

Commit e8d7544, 2026-12-22.

## `python3 -c "import json,collections; c=collections.Counter((json.loads(l)['commit'][:7], json.loads(l)['reason']) for l in open('results/test_access.jsonl')); [print(n, k) for k, n in c.items()]"`

```
161 ('00b46c8', 'Phase 7: the single pre-registered test run, commit 00b46c8, tag freeze')
1 ('48770ef', 'Phase 7 reporting: count test queries that nearly repeat a train query (query text only, no labels)')
```

## `git rev-parse --short freeze^{commit}`

```
00b46c8
```

## `python scripts/comparisons.py test  # table`

| Comparison | Protocol | Metric | Slice | a | b | Kind | a - b [95% CI] | p | p adjusted | Seed spread | Lower bound > -0.005 | Queries |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 4 vs 2 | B | ndcg@10 | all | 4/fused | 2/bge_zero | primary | +0.0677 [+0.0641, +0.0712] | 0.0001 |  | 0.0009 | yes | 8956 |
| 6 vs 5 | B | ndcg@10 | all | 6/fused_student | 5/fused_teacher | primary | -0.0084 [-0.0100, -0.0069] | 0.0001 |  | 0.0014 | no | 8956 |
| 7 vs 3 | B | ndcg@10 | all | 7/gated_student | 3/bm25_minilm_tuned | primary | +0.0437 [+0.0400, +0.0474] | 0.0001 |  | 0.0021 | yes | 8956 |
| 7 vs 6 | B | ndcg@10 | all | 7/gated_student | 6/fused_student | primary | -0.0021 [-0.0029, -0.0014] | 0.0001 |  | 0.0021 (delta inside) | yes | 8956 |
| 3 vs 1 | B | irrelevant@5 | all | 3/bm25_minilm_tuned | 1/bm25_tuned | exploratory | +0.0003 [-0.0010, +0.0017] | 0.6404 |  |  | yes | 8956 |
| 3 vs 1 | B | ndcg@10 | all | 3/bm25_minilm_tuned | 1/bm25_tuned | exploratory | +0.0197 [+0.0169, +0.0224] | 0.0001 |  |  | yes | 8956 |
| 3 vs 1 | B | ndcg@10_condensed | all | 3/bm25_minilm_tuned | 1/bm25_tuned | exploratory | +0.0050 [+0.0034, +0.0065] | 0.0001 |  |  | yes | 8956 |
| 3 vs 1 | A | ndcg@10 | all | 3/bm25_minilm_tuned | 1/bm25_tuned | exploratory | +0.0147 [+0.0120, +0.0175] | 0.0001 |  |  | yes | 8956 |
| 4 vs 1 | B | irrelevant@5 | all | 4/fused | 1/bm25_tuned | exploratory | -0.0056 [-0.0072, -0.0040] | 0.0001 |  | 0.0006 | no | 8956 |
| 4 vs 1 | B | ndcg@10 | all | 4/fused | 1/bm25_tuned | exploratory | +0.0532 [+0.0494, +0.0570] | 0.0001 |  | 0.0009 | yes | 8956 |
| 4 vs 1 | B | ndcg@10_condensed | all | 4/fused | 1/bm25_tuned | exploratory | +0.1063 [+0.1021, +0.1106] | 0.0001 |  | 0.0006 | yes | 8956 |
| 4 vs 1 | A | ndcg@10 | all | 4/fused | 1/bm25_tuned | exploratory | +0.0524 [+0.0495, +0.0555] | 0.0001 |  | 0.0003 | yes | 8956 |
| 4 vs 2 | B | irrelevant@5 | all | 4/fused | 2/bge_zero | exploratory | +0.0028 [+0.0016, +0.0040] | 0.0001 |  | 0.0006 | yes | 8956 |
| 4 vs 2 | B | ndcg@10_condensed | all | 4/fused | 2/bge_zero | exploratory | +0.0665 [+0.0630, +0.0700] | 0.0001 |  | 0.0006 | yes | 8956 |
| 4 vs 2 | A | ndcg@10 | all | 4/fused | 2/bge_zero | exploratory | +0.0217 [+0.0191, +0.0243] | 0.0001 |  | 0.0003 | yes | 8956 |
| 4b vs 2 | B | ndcg@10 | all | 4b/dense_finetuned | 2/bge_zero | exploratory | +0.0579 [+0.0546, +0.0612] | 0.0001 |  | 0.0014 | yes | 8956 |
| 6 vs 3 | B | irrelevant@5 | all | 6/fused_student | 3/bm25_minilm_tuned | exploratory | -0.0080 [-0.0095, -0.0064] | 0.0001 |  | 0.0004 | no | 8956 |
| 6 vs 3 | B | ndcg@10 | all | 6/fused_student | 3/bm25_minilm_tuned | exploratory | +0.0458 [+0.0422, +0.0496] | 0.0001 |  | 0.0014 | yes | 8956 |
| 6 vs 3 | B | ndcg@10_condensed | all | 6/fused_student | 3/bm25_minilm_tuned | exploratory | +0.1087 [+0.1046, +0.1131] | 0.0001 |  | 0.0001 | yes | 8956 |
| 6 vs 3 | A | ndcg@10 | all | 6/fused_student | 3/bm25_minilm_tuned | exploratory | +0.0562 [+0.0533, +0.0592] | 0.0001 |  | 0.0006 | yes | 8956 |
| 6 vs 3 at depth 100 | B | ndcg@10 | all | 6/fused_student | 3/bm25_minilm_d100 | exploratory | +0.0428 [+0.0392, +0.0466] | 0.0001 |  | 0.0014 | yes | 8956 |
| 6 vs 4 | B | irrelevant@5 | all | 6/fused_student | 4/fused | exploratory | -0.0020 [-0.0029, -0.0012] | 0.0001 |  | 0.0006 | yes | 8956 |
| 6 vs 4 | B | ndcg@10 | all | 6/fused_student | 4/fused | exploratory | +0.0123 [+0.0105, +0.0142] | 0.0001 |  | 0.0014 | yes | 8956 |
| 6 vs 4 | B | ndcg@10_condensed | all | 6/fused_student | 4/fused | exploratory | +0.0074 [+0.0063, +0.0084] | 0.0001 |  | 0.0006 | yes | 8956 |
| 6 vs 4 | A | ndcg@10 | all | 6/fused_student | 4/fused | exploratory | +0.0185 [+0.0165, +0.0205] | 0.0001 |  | 0.0006 | yes | 8956 |
| 6 vs 5 | B | irrelevant@5 | all | 6/fused_student | 5/fused_teacher | exploratory | +0.0008 [+0.0001, +0.0015] | 0.0260 |  | 0.0004 | yes | 8956 |
| 6 vs 5 | B | ndcg@10_condensed | all | 6/fused_student | 5/fused_teacher | exploratory | -0.0025 [-0.0034, -0.0017] | 0.0001 |  | 0.0005 | yes | 8956 |
| 6 vs 5 | A | ndcg@10 | all | 6/fused_student | 5/fused_teacher | exploratory | -0.0104 [-0.0121, -0.0088] | 0.0001 |  | 0.0006 | no | 8956 |
| 7 vs 3 | B | irrelevant@5 | all | 7/gated_student | 3/bm25_minilm_tuned | exploratory | -0.0078 [-0.0094, -0.0063] | 0.0001 |  | 0.0004 | no | 8956 |
| 7 vs 3 | B | ndcg@10_condensed | all | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.1082 [+0.1041, +0.1126] | 0.0001 |  | 0.0004 | yes | 8956 |
| 7 vs 3 | A | ndcg@10 | all | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.0518 [+0.0490, +0.0548] | 0.0001 |  | 0.0027 | yes | 8956 |
| 7 vs 3 at depth 100 | B | ndcg@10 | all | 7/gated_student | 3/bm25_minilm_d100 | exploratory | +0.0407 [+0.0371, +0.0444] | 0.0001 |  | 0.0021 | yes | 8956 |
| 7 vs 6 | B | irrelevant@5 | all | 7/gated_student | 6/fused_student | exploratory | +0.0001 [-0.0002, +0.0005] | 0.4983 |  | 0.0004 (delta inside) | yes | 8956 |
| 7 vs 6 | B | ndcg@10_condensed | all | 7/gated_student | 6/fused_student | exploratory | -0.0005 [-0.0009, -0.0002] | 0.0021 |  | 0.0004 | yes | 8956 |
| 7 vs 6 | A | ndcg@10 | all | 7/gated_student | 6/fused_student | exploratory | -0.0044 [-0.0055, -0.0032] | 0.0001 |  | 0.0027 | no | 8956 |
| distillation recipe vs labels only | B | ndcg@10 | all | 6t/fused_student_torch | 6c/labels_only_torch | exploratory | +0.0067 [+0.0053, +0.0082] | 0.0001 |  | 0.0020 | yes | 8956 |
| distillation recipe vs labels only | A | ndcg@10 | all | 6t/fused_student_torch | 6c/labels_only_torch | exploratory | +0.0120 [+0.0104, +0.0136] | 0.0001 |  | 0.0006 | yes | 8956 |
| served vs PyTorch, student | B | ndcg@10 | all | 6/fused_student | 6t/fused_student_torch | exploratory | -0.0006 [-0.0011, -0.0001] | 0.0204 |  | 0.0017 (delta inside) | yes | 8956 |
| teacher scores vs labels, same start | B | ndcg@10 | all | 6t/both_losses_torch | 6c/labels_tinit_torch | exploratory | +0.0033 [+0.0024, +0.0042] | 0.0001 |  | 0.0015 | yes | 8956 |
| teacher scores vs labels, same start | A | ndcg@10 | all | 6t/both_losses_torch | 6c/labels_tinit_torch | exploratory | +0.0044 [+0.0034, +0.0054] | 0.0001 |  | 0.0007 | yes | 8956 |

## `python scripts/comparisons.py test --slices  # table`

| Comparison | Protocol | Metric | Slice | a | b | Kind | a - b [95% CI] | p | p adjusted | Seed spread | Lower bound > -0.005 | Queries |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 4 vs 2 | B | ndcg@10 | brand=brand | 4/fused | 2/bge_zero | exploratory | +0.0463 [+0.0360, +0.0567] | 0.0001 | 0.0001 (m=64) | 0.0047 | yes | 1039 |
| 4 vs 2 | B | ndcg@10 | brand=generic | 4/fused | 2/bge_zero | exploratory | +0.0705 [+0.0668, +0.0742] | 0.0001 | 0.0001 (m=64) | 0.0010 | yes | 7917 |
| 4 vs 2 | B | ndcg@10 | density=17-39 | 4/fused | 2/bge_zero | exploratory | +0.0529 [+0.0411, +0.0647] | 0.0001 | 0.0001 (m=64) | 0.0001 | yes | 573 |
| 4 vs 2 | B | ndcg@10 | density=40+ | 4/fused | 2/bge_zero | exploratory | +0.0730 [+0.0638, +0.0825] | 0.0001 | 0.0001 (m=64) | 0.0031 | yes | 1294 |
| 4 vs 2 | B | ndcg@10 | density=<=16 | 4/fused | 2/bge_zero | exploratory | +0.0679 [+0.0639, +0.0720] | 0.0001 | 0.0001 (m=64) | 0.0006 | yes | 7089 |
| 4 vs 2 | B | ndcg@10 | length=1-2 | 4/fused | 2/bge_zero | exploratory | +0.0542 [+0.0462, +0.0623] | 0.0001 | 0.0001 (m=64) | 0.0012 | yes | 1755 |
| 4 vs 2 | B | ndcg@10 | length=3-4 | 4/fused | 2/bge_zero | exploratory | +0.0735 [+0.0686, +0.0784] | 0.0001 | 0.0001 (m=64) | 0.0011 | yes | 4582 |
| 4 vs 2 | B | ndcg@10 | length=5+ | 4/fused | 2/bge_zero | exploratory | +0.0666 [+0.0602, +0.0730] | 0.0001 | 0.0001 (m=64) | 0.0011 | yes | 2619 |
| 4 vs 2 | B | ndcg@10 | rarity=common | 4/fused | 2/bge_zero | exploratory | +0.0801 [+0.0739, +0.0863] | 0.0001 | 0.0001 (m=64) | 0.0017 | yes | 3003 |
| 4 vs 2 | B | ndcg@10 | rarity=middle | 4/fused | 2/bge_zero | exploratory | +0.0775 [+0.0711, +0.0838] | 0.0001 | 0.0001 (m=64) | 0.0020 | yes | 2919 |
| 4 vs 2 | B | ndcg@10 | rarity=rare | 4/fused | 2/bge_zero | exploratory | +0.0461 [+0.0406, +0.0517] | 0.0001 | 0.0001 (m=64) | 0.0037 | yes | 3034 |
| 4 vs 2 | B | ndcg@10 | source=behavioral | 4/fused | 2/bge_zero | exploratory | +0.0543 [+0.0321, +0.0774] | 0.0001 | 0.0001 (m=64) | 0.0147 | yes | 223 |
| 4 vs 2 | B | ndcg@10 | source=negations | 4/fused | 2/bge_zero | exploratory | +0.0808 [+0.0686, +0.0938] | 0.0001 | 0.0001 (m=64) | 0.0032 | yes | 689 |
| 4 vs 2 | B | ndcg@10 | source=nlqec | 4/fused | 2/bge_zero | exploratory | +0.0255 [+0.0029, +0.0505] | 0.0435 | 0.0506 (m=64) | 0.0203 | yes | 30 |
| 4 vs 2 | B | ndcg@10 | source=other | 4/fused | 2/bge_zero | exploratory | +0.0672 [+0.0633, +0.0711] | 0.0001 | 0.0001 (m=64) | 0.0007 | yes | 7233 |
| 4 vs 2 | B | ndcg@10 | source=parse_pattern | 4/fused | 2/bge_zero | exploratory | +0.0664 [+0.0549, +0.0781] | 0.0001 | 0.0001 (m=64) | 0.0006 | yes | 781 |
| 6 vs 5 | B | ndcg@10 | brand=brand | 6/fused_student | 5/fused_teacher | exploratory | -0.0094 [-0.0147, -0.0041] | 0.0007 | 0.0010 (m=64) | 0.0066 | no | 1039 |
| 6 vs 5 | B | ndcg@10 | brand=generic | 6/fused_student | 5/fused_teacher | exploratory | -0.0083 [-0.0099, -0.0066] | 0.0001 | 0.0001 (m=64) | 0.0008 | no | 7917 |
| 6 vs 5 | B | ndcg@10 | density=17-39 | 6/fused_student | 5/fused_teacher | exploratory | -0.0034 [-0.0083, +0.0014] | 0.1732 | 0.1911 (m=64) | 0.0041 (delta inside) | no | 573 |
| 6 vs 5 | B | ndcg@10 | density=40+ | 6/fused_student | 5/fused_teacher | exploratory | -0.0045 [-0.0080, -0.0011] | 0.0094 | 0.0120 (m=64) | 0.0046 (delta inside) | no | 1294 |
| 6 vs 5 | B | ndcg@10 | density=<=16 | 6/fused_student | 5/fused_teacher | exploratory | -0.0095 [-0.0113, -0.0076] | 0.0001 | 0.0001 (m=64) | 0.0012 | no | 7089 |
| 6 vs 5 | B | ndcg@10 | length=1-2 | 6/fused_student | 5/fused_teacher | exploratory | -0.0080 [-0.0113, -0.0046] | 0.0001 | 0.0001 (m=64) | 0.0012 | no | 1755 |
| 6 vs 5 | B | ndcg@10 | length=3-4 | 6/fused_student | 5/fused_teacher | exploratory | -0.0091 [-0.0113, -0.0069] | 0.0001 | 0.0001 (m=64) | 0.0016 | no | 4582 |
| 6 vs 5 | B | ndcg@10 | length=5+ | 6/fused_student | 5/fused_teacher | exploratory | -0.0075 [-0.0105, -0.0044] | 0.0001 | 0.0001 (m=64) | 0.0024 | no | 2619 |
| 6 vs 5 | B | ndcg@10 | rarity=common | 6/fused_student | 5/fused_teacher | exploratory | -0.0064 [-0.0089, -0.0039] | 0.0001 | 0.0001 (m=64) | 0.0012 | no | 3003 |
| 6 vs 5 | B | ndcg@10 | rarity=middle | 6/fused_student | 5/fused_teacher | exploratory | -0.0113 [-0.0143, -0.0083] | 0.0001 | 0.0001 (m=64) | 0.0012 | no | 2919 |
| 6 vs 5 | B | ndcg@10 | rarity=rare | 6/fused_student | 5/fused_teacher | exploratory | -0.0075 [-0.0101, -0.0049] | 0.0001 | 0.0001 (m=64) | 0.0024 | no | 3034 |
| 6 vs 5 | B | ndcg@10 | source=behavioral | 6/fused_student | 5/fused_teacher | exploratory | -0.0020 [-0.0101, +0.0060] | 0.6348 | 0.6449 (m=64) | 0.0114 (delta inside) | no | 223 |
| 6 vs 5 | B | ndcg@10 | source=negations | 6/fused_student | 5/fused_teacher | exploratory | -0.0030 [-0.0073, +0.0012] | 0.1599 | 0.1795 (m=64) | 0.0056 (delta inside) | no | 689 |
| 6 vs 5 | B | ndcg@10 | source=nlqec | 6/fused_student | 5/fused_teacher | exploratory | -0.0094 [-0.0311, +0.0118] | 0.4125 | 0.4258 (m=64) | 0.0217 (delta inside) | no | 30 |
| 6 vs 5 | B | ndcg@10 | source=other | 6/fused_student | 5/fused_teacher | exploratory | -0.0094 [-0.0112, -0.0076] | 0.0001 | 0.0001 (m=64) | 0.0014 | no | 7233 |
| 6 vs 5 | B | ndcg@10 | source=parse_pattern | 6/fused_student | 5/fused_teacher | exploratory | -0.0058 [-0.0103, -0.0012] | 0.0137 | 0.0172 (m=64) | 0.0042 | no | 781 |
| 7 vs 3 | B | ndcg@10 | brand=brand | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.0395 [+0.0276, +0.0514] | 0.0001 | 0.0001 (m=64) | 0.0065 | yes | 1039 |
| 7 vs 3 | B | ndcg@10 | brand=generic | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.0442 [+0.0403, +0.0481] | 0.0001 | 0.0001 (m=64) | 0.0017 | yes | 7917 |
| 7 vs 3 | B | ndcg@10 | density=17-39 | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.0345 [+0.0206, +0.0480] | 0.0001 | 0.0001 (m=64) | 0.0033 | yes | 573 |
| 7 vs 3 | B | ndcg@10 | density=40+ | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.0336 [+0.0240, +0.0432] | 0.0001 | 0.0001 (m=64) | 0.0038 | yes | 1294 |
| 7 vs 3 | B | ndcg@10 | density=<=16 | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.0463 [+0.0420, +0.0504] | 0.0001 | 0.0001 (m=64) | 0.0018 | yes | 7089 |
| 7 vs 3 | B | ndcg@10 | length=1-2 | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.0227 [+0.0127, +0.0324] | 0.0001 | 0.0001 (m=64) | 0.0031 | yes | 1755 |
| 7 vs 3 | B | ndcg@10 | length=3-4 | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.0444 [+0.0392, +0.0495] | 0.0001 | 0.0001 (m=64) | 0.0021 | yes | 4582 |
| 7 vs 3 | B | ndcg@10 | length=5+ | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.0565 [+0.0503, +0.0627] | 0.0001 | 0.0001 (m=64) | 0.0019 | yes | 2619 |
| 7 vs 3 | B | ndcg@10 | rarity=common | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.0432 [+0.0372, +0.0490] | 0.0001 | 0.0001 (m=64) | 0.0027 | yes | 3003 |
| 7 vs 3 | B | ndcg@10 | rarity=middle | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.0547 [+0.0482, +0.0611] | 0.0001 | 0.0001 (m=64) | 0.0008 | yes | 2919 |
| 7 vs 3 | B | ndcg@10 | rarity=rare | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.0336 [+0.0268, +0.0404] | 0.0001 | 0.0001 (m=64) | 0.0036 | yes | 3034 |
| 7 vs 3 | B | ndcg@10 | source=behavioral | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.0147 [-0.0110, +0.0399] | 0.2619 | 0.2793 (m=64) | 0.0109 | no | 223 |
| 7 vs 3 | B | ndcg@10 | source=negations | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.0335 [+0.0220, +0.0453] | 0.0001 | 0.0001 (m=64) | 0.0033 | yes | 689 |
| 7 vs 3 | B | ndcg@10 | source=nlqec | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.0399 [+0.0103, +0.0727] | 0.0198 | 0.0239 (m=64) | 0.0250 | yes | 30 |
| 7 vs 3 | B | ndcg@10 | source=other | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.0468 [+0.0425, +0.0510] | 0.0001 | 0.0001 (m=64) | 0.0020 | yes | 7233 |
| 7 vs 3 | B | ndcg@10 | source=parse_pattern | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.0321 [+0.0204, +0.0435] | 0.0001 | 0.0001 (m=64) | 0.0046 | yes | 781 |
| 7 vs 6 | B | ndcg@10 | brand=brand | 7/gated_student | 6/fused_student | exploratory | +0.0001 [-0.0014, +0.0017] | 0.8780 | 0.8780 (m=64) | 0.0066 (delta inside) | yes | 1039 |
| 7 vs 6 | B | ndcg@10 | brand=generic | 7/gated_student | 6/fused_student | exploratory | -0.0024 [-0.0033, -0.0016] | 0.0001 | 0.0001 (m=64) | 0.0017 | yes | 7917 |
| 7 vs 6 | B | ndcg@10 | density=17-39 | 7/gated_student | 6/fused_student | exploratory | -0.0031 [-0.0060, -0.0003] | 0.0311 | 0.0369 (m=64) | 0.0041 (delta inside) | no | 573 |
| 7 vs 6 | B | ndcg@10 | density=40+ | 7/gated_student | 6/fused_student | exploratory | -0.0042 [-0.0058, -0.0025] | 0.0001 | 0.0001 (m=64) | 0.0038 | no | 1294 |
| 7 vs 6 | B | ndcg@10 | density=<=16 | 7/gated_student | 6/fused_student | exploratory | -0.0017 [-0.0026, -0.0008] | 0.0003 | 0.0004 (m=64) | 0.0018 (delta inside) | yes | 7089 |
| 7 vs 6 | B | ndcg@10 | length=1-2 | 7/gated_student | 6/fused_student | exploratory | -0.0053 [-0.0076, -0.0029] | 0.0001 | 0.0001 (m=64) | 0.0031 | no | 1755 |
| 7 vs 6 | B | ndcg@10 | length=3-4 | 7/gated_student | 6/fused_student | exploratory | -0.0019 [-0.0029, -0.0009] | 0.0004 | 0.0006 (m=64) | 0.0021 (delta inside) | yes | 4582 |
| 7 vs 6 | B | ndcg@10 | length=5+ | 7/gated_student | 6/fused_student | exploratory | -0.0005 [-0.0016, +0.0006] | 0.4070 | 0.4258 (m=64) | 0.0019 (delta inside) | yes | 2619 |
| 7 vs 6 | B | ndcg@10 | rarity=common | 7/gated_student | 6/fused_student | exploratory | -0.0017 [-0.0030, -0.0005] | 0.0040 | 0.0053 (m=64) | 0.0027 (delta inside) | yes | 3003 |
| 7 vs 6 | B | ndcg@10 | rarity=middle | 7/gated_student | 6/fused_student | exploratory | -0.0016 [-0.0028, -0.0004] | 0.0084 | 0.0110 (m=64) | 0.0008 | yes | 2919 |
| 7 vs 6 | B | ndcg@10 | rarity=rare | 7/gated_student | 6/fused_student | exploratory | -0.0031 [-0.0046, -0.0015] | 0.0001 | 0.0001 (m=64) | 0.0036 (delta inside) | yes | 3034 |
| 7 vs 6 | B | ndcg@10 | source=behavioral | 7/gated_student | 6/fused_student | exploratory | -0.0042 [-0.0093, +0.0005] | 0.0805 | 0.0920 (m=64) | 0.0109 (delta inside) | no | 223 |
| 7 vs 6 | B | ndcg@10 | source=negations | 7/gated_student | 6/fused_student | exploratory | -0.0026 [-0.0049, -0.0005] | 0.0193 | 0.0238 (m=64) | 0.0033 (delta inside) | yes | 689 |
| 7 vs 6 | B | ndcg@10 | source=nlqec | 7/gated_student | 6/fused_student | exploratory | +0.0114 [-0.0057, +0.0281] | 0.2058 | 0.2232 (m=64) | 0.0250 (delta inside) | no | 30 |
| 7 vs 6 | B | ndcg@10 | source=other | 7/gated_student | 6/fused_student | exploratory | -0.0019 [-0.0028, -0.0011] | 0.0001 | 0.0001 (m=64) | 0.0020 (delta inside) | yes | 7233 |
| 7 vs 6 | B | ndcg@10 | source=parse_pattern | 7/gated_student | 6/fused_student | exploratory | -0.0034 [-0.0055, -0.0014] | 0.0011 | 0.0015 (m=64) | 0.0046 (delta inside) | no | 781 |

## `python scripts/facts.py data/near_duplicates  # table`

| Topic | Name | Value | Unit | Context |
| --- | --- | --- | --- | --- |
| data/near_duplicates | train-dev, punctuation and case ignored | 0 | queries | dev queries with a near-repeat in train |
| data/near_duplicates | train-dev, word order ignored | 2 | queries | dev queries with a near-repeat in train |
| data/near_duplicates | train-policy, punctuation and case ignored | 0 | queries | policy queries with a near-repeat in train |
| data/near_duplicates | train-policy, word order ignored | 6 | queries | policy queries with a near-repeat in train |
| data/near_duplicates | train-test, punctuation and case ignored | 5 | queries | test queries with a near-repeat in train |
| data/near_duplicates | train-test, word order ignored | 15 | queries | test queries with a near-repeat in train |

## `cat results/latency_final.md  # table`

| System | Clients | Mean ms | p50 | p95 | p99 | QPS | CPU s/query | RSS GB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bm25.t1 | 1 | 7 | 7 | 10 | 11 | 136.2 | 0.006 | 0.61 |
| bm25.t1 | 5 | 14 | 13 | 22 | 26 | 360.0 | 0.006 | 0.76 |
| bm25.t1 | 10 | 30 | 29 | 46 | 54 | 335.4 | 0.006 | 0.80 |
| bm25.t1 | 25 | 75 | 73 | 100 | 160 | 332.0 | 0.006 | 1.12 |
| bm25.t1 | sustainable |  |  |  |  | 288.0 | US$0.00038 per 1k (projected) |  |
| bm25_ce.t1 | 1 | 299 | 294 | 422 | 517 | 3.3 | 0.286 | 0.78 |
| bm25_ce.t1 | 5 | 386 | 368 | 628 | 743 | 12.9 | 0.301 | 1.07 |
| bm25_ce.t1 | 10 | 771 | 730 | 1384 | 1961 | 12.8 | 0.304 | 1.32 |
| bm25_ce.t1 | 25 | 1957 | 1944 | 3659 | 5118 | 12.2 | 0.302 | 2.01 |
| bm25_ce.t1 | sustainable |  |  |  |  | 9.0 | US$0.012 per 1k (projected) |  |
| dense.t1 | 1 | 69 | 69 | 79 | 82 | 14.4 | 0.063 | 3.36 |
| dense.t1 | 5 | 79 | 74 | 121 | 150 | 63.1 | 0.063 | 3.38 |
| dense.t1 | 10 | 159 | 148 | 289 | 343 | 62.6 | 0.062 | 3.40 |
| dense.t1 | 25 | 400 | 317 | 813 | 910 | 61.9 | 0.062 | 3.44 |
| dense.t1 | sustainable |  |  |  |  | 50.5 | US$0.0021 per 1k (projected) |  |
| fused.t1 | 1 | 41 | 36 | 62 | 66 | 24.3 | 0.039 | 3.65 |
| fused.t1 | 5 | 57 | 52 | 89 | 101 | 87.3 | 0.044 | 3.85 |
| fused.t1 | 10 | 111 | 107 | 184 | 226 | 89.5 | 0.043 | 4.02 |
| fused.t1 | 25 | 272 | 267 | 407 | 493 | 91.0 | 0.043 | 4.59 |
| fused.t1 | sustainable |  |  |  |  | 81.9 | US$0.0013 per 1k (projected) |  |
| fused_ce.t1 | 1 | 223 | 219 | 303 | 324 | 4.5 | 0.218 | 3.79 |
| fused_ce.t1 | 5 | 288 | 267 | 456 | 555 | 17.2 | 0.227 | 4.14 |
| fused_ce.t1 | 10 | 574 | 537 | 1072 | 1417 | 17.2 | 0.228 | 4.55 |
| fused_ce.t1 | 25 | 1460 | 1416 | 2377 | 2990 | 16.6 | 0.227 | 5.54 |
| fused_ce.t1 | sustainable |  |  |  |  | 12.1 | US$0.009 per 1k (projected) |  |
| gated.t1 | 1 | 184 | 209 | 302 | 332 | 5.4 | 0.174 | 3.82 |
| gated.t1 | 5 | 224 | 235 | 452 | 547 | 22.2 | 0.177 | 4.17 |
| gated.t1 | 10 | 458 | 465 | 938 | 1287 | 21.7 | 0.181 | 4.55 |
| gated.t1 | 25 | 1141 | 1202 | 2323 | 2876 | 21.5 | 0.179 | 5.38 |
| gated.t1 | sustainable |  |  |  |  | 15.6 | US$0.007 per 1k (projected) |  |
