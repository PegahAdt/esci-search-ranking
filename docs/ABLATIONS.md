<!-- Generated from docs/templates/ABLATIONS.md by scripts/render_docs.py. Do not edit. -->
# Ablations on dev

All numbers are on dev and are generated from the results store. Each cell is the seed-averaged value with a 95% bootstrap interval over queries. Two arms whose difference lies inside the seed spread are reported as no effect. Arms were compared, and settings chosen, on this same split, so the winners look slightly better here than they are. Test decides.

Unless a row says "served", these are PyTorch models with exact search, not the INT8 and HNSW artifacts that are served. The served systems are compared in `REPORT.md`.

## Negatives and the Substitute label (bi-encoder alone)

Protocol A, judged pool:

| System | Seeds | ndcg@10 | ndcg_full |
| --- | --- | --- | --- |
| 0 random | 3 | 0.5779 [0.5703, 0.5856] | 0.7430 [0.7367, 0.7494] |
| 1 bm25_tuned | 1 | 0.7008 [0.6914, 0.7103] | 0.8228 [0.8160, 0.8295] |
| 2 bge_zero_torch | 1 | 0.7286 [0.7194, 0.7375] | 0.8372 [0.8305, 0.8436] |
| 4d in_batch | 3 | 0.7471 [0.7380, 0.7557] | 0.8479 [0.8415, 0.8542] |
| 4d bm25 | 3 | 0.7648 [0.7563, 0.7733] | 0.8590 [0.8528, 0.8650] |
| 4d self | 3 | 0.7648 [0.7563, 0.7732] | 0.8589 [0.8527, 0.8649] |
| 4d bm25_weak | 1 | 0.7607 [0.7518, 0.7693] | 0.8562 [0.8498, 0.8624] |
| 4d bm25_subneg | 3 | 0.7661 [0.7575, 0.7744] | 0.8596 [0.8535, 0.8657] |

Protocol B, full corpus:

| System | Seeds | ndcg@10 | ndcg@10_condensed | recall@200 | irrelevant@5 | unjudged@10 |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bge_zero_torch | 1 | 0.2654 [0.2540, 0.2771] | 0.5894 [0.5774, 0.6016] | 0.6079 [0.5931, 0.6229] | 0.0214 [0.0181, 0.0250] | 0.7348 [0.7238, 0.7459] |
| 4d in_batch | 3 | 0.3181 [0.3057, 0.3304] | 0.6377 [0.6256, 0.6496] | 0.6820 [0.6679, 0.6967] | 0.0241 [0.0204, 0.0279] | 0.6882 [0.6767, 0.7000] |
| 4d bm25 | 3 | 0.3183 [0.3057, 0.3310] | 0.6442 [0.6321, 0.6563] | 0.6703 [0.6558, 0.6852] | 0.0204 [0.0171, 0.0238] | 0.7035 [0.6920, 0.7151] |
| 4d self | 3 | 0.3347 [0.3221, 0.3475] | 0.6560 [0.6439, 0.6679] | 0.6923 [0.6783, 0.7068] | 0.0222 [0.0187, 0.0259] | 0.6850 [0.6734, 0.6969] |
| 4d bm25_weak | 1 | 0.3117 [0.2991, 0.3244] | 0.6388 [0.6262, 0.6512] | 0.6666 [0.6520, 0.6819] | 0.0190 [0.0158, 0.0225] | 0.7093 [0.6978, 0.7209] |
| 4d bm25_subneg | 3 | 0.3209 [0.3082, 0.3335] | 0.6456 [0.6333, 0.6577] | 0.6718 [0.6574, 0.6868] | 0.0211 [0.0177, 0.0245] | 0.7002 [0.6887, 0.7119] |

- `in_batch`: other queries' products are the only negatives.
- `bm25`: plus mined negatives from BM25. Substitutes are left out.
- `self`: like `bm25`, but trained again from scratch with negatives also mined by the `bm25` model.
- `bm25_weak`: Substitutes are weak positives. `bm25_subneg`: Substitutes are negatives.

Of 50 unlabelled mined negatives, a check of the titles found 8% clearly relevant, and 14% when borderline cases count (4 of 50 sampled unjudged negatives of the self arm, 95% Wilson interval 0.032 to 0.188; read by Claude from the title, not by a person).

## Fused with BM25 (system 4)

| System | Seeds | ndcg@10 | ndcg@10_condensed | recall@200 | irrelevant@5 | unjudged@10 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 bm25_tuned | 1 | 0.2849 [0.2726, 0.2973] | 0.5495 [0.5369, 0.5626] | 0.5743 [0.5586, 0.5902] | 0.0318 [0.0273, 0.0365] | 0.7020 [0.6898, 0.7146] |
| 4f in_batch | 3 | 0.3318 [0.3195, 0.3442] | 0.6437 [0.6319, 0.6552] | 0.6973 [0.6833, 0.7117] | 0.0266 [0.0226, 0.0307] | 0.6711 [0.6593, 0.6832] |
| 4f bm25 | 3 | 0.3394 [0.3268, 0.3520] | 0.6561 [0.6442, 0.6680] | 0.6985 [0.6844, 0.7130] | 0.0231 [0.0194, 0.0268] | 0.6774 [0.6654, 0.6894] |
| 4f self | 3 | 0.3461 [0.3335, 0.3585] | 0.6604 [0.6487, 0.6719] | 0.7077 [0.6936, 0.7220] | 0.0249 [0.0212, 0.0289] | 0.6658 [0.6538, 0.6779] |
| 4f bm25_weak | 1 | 0.3348 [0.3221, 0.3476] | 0.6532 [0.6411, 0.6653] | 0.6960 [0.6818, 0.7108] | 0.0233 [0.0196, 0.0272] | 0.6810 [0.6689, 0.6933] |
| 4f bm25_subneg | 3 | 0.3406 [0.3280, 0.3533] | 0.6566 [0.6447, 0.6684] | 0.6975 [0.6832, 0.7121] | 0.0242 [0.0206, 0.0281] | 0.6751 [0.6631, 0.6872] |

## Teacher and product text (system 5)

Protocol A, the reranker alone:

| System | Seeds | ndcg@10 | ndcg_full | irrelevant@5 |
| --- | --- | --- | --- | --- |
| 0 random | 3 | 0.5779 [0.5703, 0.5856] | 0.7430 [0.7367, 0.7494] | 0.1680 [0.1577, 0.1783] |
| 5 teacher_title | 1 | 0.7710 [0.7623, 0.7797] | 0.8642 [0.8579, 0.8704] | 0.1017 [0.0928, 0.1108] |
| 5 teacher | 3 | 0.7741 [0.7657, 0.7824] | 0.8659 [0.8597, 0.8719] | 0.1012 [0.0924, 0.1102] |
| 5 teacher_bullets | 3 | 0.7874 [0.7790, 0.7954] | 0.8737 [0.8677, 0.8796] | 0.0982 [0.0895, 0.1071] |

Protocol B, depth 25, the reranker alone decides the order of the top 25:

| System | Seeds | ndcg@10 | ndcg@10_condensed | irrelevant@5 | unjudged@10 |
| --- | --- | --- | --- | --- | --- |
| 5 teacher_title_d25 | 1 | 0.3457 [0.3327, 0.3587] | 0.6707 [0.6588, 0.6824] | 0.0193 [0.0160, 0.0229] | 0.6874 [0.6756, 0.6992] |
| 5 teacher_d25 | 3 | 0.3490 [0.3362, 0.3622] | 0.6707 [0.6588, 0.6824] | 0.0192 [0.0160, 0.0226] | 0.6855 [0.6738, 0.6972] |
| 5 teacher_bullets_d25 | 3 | 0.3574 [0.3444, 0.3704] | 0.6737 [0.6617, 0.6854] | 0.0207 [0.0172, 0.0243] | 0.6804 [0.6689, 0.6922] |

- `teacher_title`: title only, 64 tokens. `teacher`: title and brand, 80 tokens. `teacher_bullets`: title, brand and bullet points, 256 tokens.

## Distillation and student size (system 6)

All students read title and brand at 80 tokens. Protocol A, the reranker alone:

| System | Seeds | ndcg@10 | ndcg_full | irrelevant@5 |
| --- | --- | --- | --- | --- |
| 0 random | 3 | 0.5779 [0.5703, 0.5856] | 0.7430 [0.7367, 0.7494] | 0.1680 [0.1577, 0.1783] |
| 5 teacher_bullets | 3 | 0.7874 [0.7790, 0.7954] | 0.8737 [0.8677, 0.8796] | 0.0982 [0.0895, 0.1071] |
| 6 st6_labels_only | 3 | 0.7531 [0.7445, 0.7616] | 0.8541 [0.8478, 0.8602] | 0.1082 [0.0992, 0.1175] |
| 6 st6_labels_tinit | 3 | 0.7600 [0.7514, 0.7683] | 0.8580 [0.8519, 0.8640] | 0.1066 [0.0976, 0.1158] |
| 6 st6_logits | 3 | 0.7664 [0.7579, 0.7748] | 0.8615 [0.8553, 0.8676] | 0.1033 [0.0945, 0.1125] |
| 6 st6_ranking | 3 | 0.7675 [0.7590, 0.7759] | 0.8628 [0.8567, 0.8690] | 0.1051 [0.0962, 0.1143] |
| 6 st6_both | 3 | 0.7671 [0.7586, 0.7755] | 0.8624 [0.8562, 0.8686] | 0.1032 [0.0945, 0.1124] |
| 6 st6_cand | 3 | 0.7694 [0.7608, 0.7779] | 0.8636 [0.8573, 0.8697] | 0.1036 [0.0947, 0.1127] |
| 6 st3_labels_only | 3 | 0.7210 [0.7119, 0.7298] | 0.8343 [0.8277, 0.8408] | 0.1199 [0.1104, 0.1296] |
| 6 st3_both | 3 | 0.7311 [0.7221, 0.7397] | 0.8403 [0.8338, 0.8468] | 0.1174 [0.1077, 0.1270] |
| 6 st3_cand | 1 | 0.7391 [0.7301, 0.7479] | 0.8450 [0.8383, 0.8516] | 0.1143 [0.1047, 0.1239] |

Protocol B, depth 25, the reranker alone decides the order of the top 25. The first row is the same list without reranking:

| System | Seeds | ndcg@10 | ndcg@10_condensed | irrelevant@5 | unjudged@10 |
| --- | --- | --- | --- | --- | --- |
| 4f self | 3 | 0.3461 [0.3335, 0.3585] | 0.6604 [0.6487, 0.6719] | 0.0249 [0.0212, 0.0289] | 0.6658 [0.6538, 0.6779] |
| 5 teacher_bullets_d25 | 3 | 0.3574 [0.3444, 0.3704] | 0.6737 [0.6617, 0.6854] | 0.0207 [0.0172, 0.0243] | 0.6804 [0.6689, 0.6922] |
| 6 st6_labels_only_d25 | 3 | 0.3311 [0.3186, 0.3439] | 0.6638 [0.6519, 0.6755] | 0.0232 [0.0195, 0.0271] | 0.6890 [0.6776, 0.7005] |
| 6 st6_labels_tinit_d25 | 3 | 0.3341 [0.3216, 0.3469] | 0.6657 [0.6539, 0.6774] | 0.0218 [0.0181, 0.0256] | 0.6906 [0.6792, 0.7022] |
| 6 st6_logits_d25 | 3 | 0.3394 [0.3267, 0.3524] | 0.6683 [0.6563, 0.6800] | 0.0207 [0.0173, 0.0242] | 0.6907 [0.6794, 0.7023] |
| 6 st6_ranking_d25 | 3 | 0.3413 [0.3285, 0.3543] | 0.6692 [0.6573, 0.6809] | 0.0214 [0.0179, 0.0250] | 0.6886 [0.6771, 0.7004] |
| 6 st6_both_d25 | 3 | 0.3412 [0.3284, 0.3541] | 0.6690 [0.6570, 0.6807] | 0.0204 [0.0170, 0.0239] | 0.6899 [0.6785, 0.7016] |
| 6 st6_cand_d25 | 3 | 0.3443 [0.3315, 0.3574] | 0.6702 [0.6582, 0.6819] | 0.0209 [0.0174, 0.0245] | 0.6893 [0.6779, 0.7009] |
| 6 st3_labels_only_d25 | 3 | 0.3149 [0.3025, 0.3272] | 0.6556 [0.6438, 0.6671] | 0.0283 [0.0240, 0.0329] | 0.6860 [0.6744, 0.6980] |
| 6 st3_both_d25 | 3 | 0.3182 [0.3057, 0.3307] | 0.6573 [0.6455, 0.6688] | 0.0277 [0.0235, 0.0321] | 0.6883 [0.6767, 0.7002] |
| 6 st3_cand_d25 | 1 | 0.3216 [0.3091, 0.3342] | 0.6594 [0.6475, 0.6709] | 0.0254 [0.0214, 0.0297] | 0.6902 [0.6787, 0.7022] |

- `labels_only`: no teacher anywhere. `labels_tinit`: starts from the teacher's layers, never sees its scores.
- `logits`, `ranking`, `both`: which teacher losses are added to the label loss.
- `cand`: `both`, plus unlabelled first-stage candidates scored by the teacher. This arm was added after the others had been seen on dev (D23).
- `st6` keeps half of the teacher's layers, `st3` a quarter.

## Rerank depth

The first-stage order has weight 0 (the reranker alone decides) or 1 (the served setting, `_w1`).

Teacher:

| System | Seeds | ndcg@10 | ndcg@10_condensed | irrelevant@5 | unjudged@10 |
| --- | --- | --- | --- | --- | --- |
| 5 teacher_bullets_d10 | 3 | 0.3555 [0.3427, 0.3685] | 0.6694 [0.6574, 0.6810] | 0.0228 [0.0191, 0.0267] | 0.6659 [0.6536, 0.6781] |
| 5 teacher_bullets_d25 | 3 | 0.3574 [0.3444, 0.3704] | 0.6737 [0.6617, 0.6854] | 0.0207 [0.0172, 0.0243] | 0.6804 [0.6689, 0.6922] |
| 5 teacher_bullets | 3 | 0.3487 [0.3360, 0.3617] | 0.6771 [0.6650, 0.6889] | 0.0201 [0.0168, 0.0237] | 0.6949 [0.6837, 0.7063] |
| 5 teacher_bullets_d100 | 3 | 0.3404 [0.3277, 0.3535] | 0.6804 [0.6683, 0.6922] | 0.0190 [0.0157, 0.0224] | 0.7064 [0.6954, 0.7176] |
| 5 teacher_bullets_d10_w1 | 3 | 0.3572 [0.3444, 0.3701] | 0.6674 [0.6554, 0.6790] | 0.0235 [0.0198, 0.0275] | 0.6659 [0.6536, 0.6781] |
| 5 teacher_bullets_d25_w1 | 3 | 0.3701 [0.3571, 0.3832] | 0.6721 [0.6601, 0.6836] | 0.0229 [0.0191, 0.0267] | 0.6596 [0.6478, 0.6716] |
| 5 teacher_bullets_w1 | 3 | 0.3722 [0.3593, 0.3851] | 0.6752 [0.6632, 0.6868] | 0.0223 [0.0187, 0.0262] | 0.6610 [0.6492, 0.6729] |
| 5 teacher_bullets_d100_w1 | 3 | 0.3716 [0.3586, 0.3849] | 0.6783 [0.6663, 0.6899] | 0.0218 [0.0183, 0.0256] | 0.6644 [0.6525, 0.6760] |

Student:

| System | Seeds | ndcg@10 | ndcg@10_condensed | irrelevant@5 | unjudged@10 |
| --- | --- | --- | --- | --- | --- |
| 6 st6_cand_d10 | 3 | 0.3509 [0.3380, 0.3639] | 0.6672 [0.6552, 0.6788] | 0.0221 [0.0184, 0.0259] | 0.6659 [0.6536, 0.6781] |
| 6 st6_cand_d25 | 3 | 0.3443 [0.3315, 0.3574] | 0.6702 [0.6582, 0.6819] | 0.0209 [0.0174, 0.0245] | 0.6893 [0.6779, 0.7009] |
| 6 st6_cand | 3 | 0.3345 [0.3218, 0.3474] | 0.6717 [0.6598, 0.6835] | 0.0207 [0.0172, 0.0242] | 0.7049 [0.6937, 0.7162] |
| 6 st6_cand_d100 | 3 | 0.3221 [0.3096, 0.3349] | 0.6725 [0.6605, 0.6843] | 0.0192 [0.0160, 0.0226] | 0.7207 [0.7096, 0.7317] |
| 6 st6_cand_d10_w1 | 3 | 0.3552 [0.3423, 0.3680] | 0.6671 [0.6551, 0.6786] | 0.0236 [0.0199, 0.0276] | 0.6659 [0.6536, 0.6781] |
| 6 st6_cand_d25_w1 | 3 | 0.3615 [0.3484, 0.3746] | 0.6698 [0.6579, 0.6815] | 0.0227 [0.0190, 0.0266] | 0.6647 [0.6528, 0.6769] |
| 6 st6_cand_w1 | 3 | 0.3607 [0.3478, 0.3737] | 0.6719 [0.6600, 0.6836] | 0.0224 [0.0187, 0.0263] | 0.6692 [0.6574, 0.6810] |
| 6 st6_cand_d100_w1 | 3 | 0.3598 [0.3469, 0.3729] | 0.6741 [0.6622, 0.6858] | 0.0223 [0.0187, 0.0261] | 0.6724 [0.6606, 0.6843] |

A row without `_d` has depth 50.

## Comparisons

| Comparison | Protocol | Metric | Slice | a | b | Kind | a - b [95% CI] | p | p adjusted | Seed spread | Lower bound > -0.005 | Queries |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 4 vs 2 | B | ndcg@10 | all | 4/fused | 2/bge_zero | primary | +0.0789 [+0.0713, +0.0865] | 0.0001 |  | 0.0007 | yes | 2091 |
| 6 vs 5 | B | ndcg@10 | all | 6/fused_student | 5/fused_teacher | primary | -0.0103 [-0.0137, -0.0069] | 0.0001 |  | 0.0022 | no | 2091 |
| 7 vs 3 | B | ndcg@10 | all | 7/gated_student | 3/bm25_minilm_tuned | primary | +0.0501 [+0.0422, +0.0581] | 0.0001 |  | 0.0013 | yes | 2091 |
| 7 vs 6 | B | ndcg@10 | all | 7/gated_student | 6/fused_student | primary | -0.0029 [-0.0047, -0.0011] | 0.0011 |  | 0.0022 | yes | 2091 |
| 3 layers: both losses vs labels only | B | ndcg@10 | all | 6/st3_both_d25 | 6/st3_labels_only_d25 | exploratory | +0.0033 [-0.0001, +0.0067] | 0.0598 |  | 0.0018 | yes | 2091 |
| 3 layers: both losses vs labels only | A | ndcg@10 | all | 6/st3_both | 6/st3_labels_only | exploratory | +0.0101 [+0.0068, +0.0135] | 0.0001 |  | 0.0024 | yes | 2091 |
| 3 vs 1 | B | irrelevant@5 | all | 3/bm25_minilm_tuned | 1/bm25_tuned | exploratory | -0.0018 [-0.0046, +0.0010] | 0.2147 |  |  | yes | 2091 |
| 3 vs 1 | B | ndcg@10 | all | 3/bm25_minilm_tuned | 1/bm25_tuned | exploratory | +0.0196 [+0.0137, +0.0257] | 0.0001 |  |  | yes | 2091 |
| 3 vs 1 | B | ndcg@10_condensed | all | 3/bm25_minilm_tuned | 1/bm25_tuned | exploratory | +0.0035 [+0.0004, +0.0067] | 0.0278 |  |  | yes | 2091 |
| 3 vs 1 | A | ndcg@10 | all | 3/bm25_minilm_tuned | 1/bm25_tuned | exploratory | +0.0130 [+0.0073, +0.0187] | 0.0001 |  |  | yes | 2091 |
| 4 vs 1 | B | irrelevant@5 | all | 4/fused | 1/bm25_tuned | exploratory | -0.0074 [-0.0108, -0.0040] | 0.0001 |  | 0.0005 | no | 2091 |
| 4 vs 1 | B | ndcg@10 | all | 4/fused | 1/bm25_tuned | exploratory | +0.0593 [+0.0513, +0.0671] | 0.0001 |  | 0.0007 | yes | 2091 |
| 4 vs 1 | B | ndcg@10_condensed | all | 4/fused | 1/bm25_tuned | exploratory | +0.1106 [+0.1017, +0.1197] | 0.0001 |  | 0.0011 | yes | 2091 |
| 4 vs 1 | A | ndcg@10 | all | 4/fused | 1/bm25_tuned | exploratory | +0.0535 [+0.0472, +0.0598] | 0.0001 |  | 0.0014 | yes | 2091 |
| 4 vs 2 | B | irrelevant@5 | all | 4/fused | 2/bge_zero | exploratory | +0.0034 [+0.0008, +0.0060] | 0.0111 |  | 0.0005 | yes | 2091 |
| 4 vs 2 | B | ndcg@10_condensed | all | 4/fused | 2/bge_zero | exploratory | +0.0722 [+0.0651, +0.0795] | 0.0001 |  | 0.0011 | yes | 2091 |
| 4 vs 2 | A | ndcg@10 | all | 4/fused | 2/bge_zero | exploratory | +0.0258 [+0.0204, +0.0312] | 0.0001 |  | 0.0014 | yes | 2091 |
| 4b vs 2 | B | ndcg@10 | all | 4b/dense_finetuned | 2/bge_zero | exploratory | +0.0683 [+0.0611, +0.0757] | 0.0001 |  | 0.0014 | yes | 2091 |
| 6 vs 3 | B | irrelevant@5 | all | 6/fused_student | 3/bm25_minilm_tuned | exploratory | -0.0083 [-0.0117, -0.0050] | 0.0001 |  | 0.0011 | no | 2091 |
| 6 vs 3 | B | ndcg@10 | all | 6/fused_student | 3/bm25_minilm_tuned | exploratory | +0.0530 [+0.0450, +0.0611] | 0.0001 |  | 0.0022 | yes | 2091 |
| 6 vs 3 | B | ndcg@10_condensed | all | 6/fused_student | 3/bm25_minilm_tuned | exploratory | +0.1163 [+0.1076, +0.1253] | 0.0001 |  | 0.0007 | yes | 2091 |
| 6 vs 3 | A | ndcg@10 | all | 6/fused_student | 3/bm25_minilm_tuned | exploratory | +0.0602 [+0.0540, +0.0663] | 0.0001 |  | 0.0031 | yes | 2091 |
| 6 vs 3 at depth 100 | B | ndcg@10 | all | 6/fused_student | 3/bm25_minilm_d100 | exploratory | +0.0501 [+0.0423, +0.0580] | 0.0001 |  | 0.0022 | yes | 2091 |
| 6 vs 3 layers | B | ndcg@10 | all | 6/st6_both_d25 | 6/st3_both_d25 | exploratory | +0.0230 [+0.0173, +0.0289] | 0.0001 |  | 0.0040 | yes | 2091 |
| 6 vs 3 layers | A | ndcg@10 | all | 6/st6_both | 6/st3_both | exploratory | +0.0360 [+0.0297, +0.0422] | 0.0001 |  | 0.0023 | yes | 2091 |
| 6 vs 4 | B | irrelevant@5 | all | 6/fused_student | 4/fused | exploratory | -0.0027 [-0.0046, -0.0008] | 0.0062 |  | 0.0011 | yes | 2091 |
| 6 vs 4 | B | ndcg@10 | all | 6/fused_student | 4/fused | exploratory | +0.0134 [+0.0094, +0.0174] | 0.0001 |  | 0.0022 | yes | 2091 |
| 6 vs 4 | B | ndcg@10_condensed | all | 6/fused_student | 4/fused | exploratory | +0.0092 [+0.0070, +0.0114] | 0.0001 |  | 0.0011 | yes | 2091 |
| 6 vs 4 | A | ndcg@10 | all | 6/fused_student | 4/fused | exploratory | +0.0196 [+0.0154, +0.0239] | 0.0001 |  | 0.0031 | yes | 2091 |
| 6 vs 5 | B | irrelevant@5 | all | 6/fused_student | 5/fused_teacher | exploratory | -0.0003 [-0.0018, +0.0012] | 0.7000 |  | 0.0011 (delta inside) | yes | 2091 |
| 6 vs 5 | B | ndcg@10_condensed | all | 6/fused_student | 5/fused_teacher | exploratory | -0.0026 [-0.0043, -0.0009] | 0.0022 |  | 0.0007 | yes | 2091 |
| 6 vs 5 | A | ndcg@10 | all | 6/fused_student | 5/fused_teacher | exploratory | -0.0124 [-0.0158, -0.0089] | 0.0001 |  | 0.0031 | no | 2091 |
| 7 vs 3 | B | irrelevant@5 | all | 7/gated_student | 3/bm25_minilm_tuned | exploratory | -0.0073 [-0.0107, -0.0040] | 0.0001 |  | 0.0009 | no | 2091 |
| 7 vs 3 | B | ndcg@10_condensed | all | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.1154 [+0.1067, +0.1244] | 0.0001 |  | 0.0006 | yes | 2091 |
| 7 vs 3 | A | ndcg@10 | all | 7/gated_student | 3/bm25_minilm_tuned | exploratory | +0.0557 [+0.0498, +0.0619] | 0.0001 |  | 0.0043 | yes | 2091 |
| 7 vs 3 at depth 100 | B | ndcg@10 | all | 7/gated_student | 3/bm25_minilm_d100 | exploratory | +0.0472 [+0.0394, +0.0550] | 0.0001 |  | 0.0013 | yes | 2091 |
| 7 vs 6 | B | irrelevant@5 | all | 7/gated_student | 6/fused_student | exploratory | +0.0009 [+0.0001, +0.0019] | 0.0530 |  | 0.0011 (delta inside) | yes | 2091 |
| 7 vs 6 | B | ndcg@10_condensed | all | 7/gated_student | 6/fused_student | exploratory | -0.0009 [-0.0015, -0.0003] | 0.0041 |  | 0.0007 | yes | 2091 |
| 7 vs 6 | A | ndcg@10 | all | 7/gated_student | 6/fused_student | exploratory | -0.0044 [-0.0067, -0.0021] | 0.0002 |  | 0.0043 | no | 2091 |
| Substitute as negative vs excluded | B | ndcg@10 | all | 4d/bm25_subneg | 4d/bm25 | exploratory | +0.0025 [+0.0001, +0.0049] | 0.0413 |  | 0.0042 (delta inside) | yes | 2091 |
| Substitute as negative vs excluded | A | ndcg@10 | all | 4d/bm25_subneg | 4d/bm25 | exploratory | +0.0012 [-0.0005, +0.0030] | 0.1732 |  | 0.0015 (delta inside) | yes | 2091 |
| Substitute weak positive vs excluded | B | ndcg@10 | all | 4d/bm25_weak | 4d/bm25 | exploratory | -0.0067 [-0.0092, -0.0041] | 0.0001 |  | 0.0042 | no | 2091 |
| Substitute weak positive vs excluded | A | ndcg@10 | all | 4d/bm25_weak | 4d/bm25 | exploratory | -0.0041 [-0.0062, -0.0021] | 0.0002 |  | 0.0015 | no | 2091 |
| bm25 vs in-batch negatives | B | ndcg@10 | all | 4d/bm25 | 4d/in_batch | exploratory | +0.0003 [-0.0042, +0.0047] | 0.9083 |  | 0.0042 (delta inside) | yes | 2091 |
| bm25 vs in-batch negatives | A | ndcg@10 | all | 4d/bm25 | 4d/in_batch | exploratory | +0.0178 [+0.0142, +0.0214] | 0.0001 |  | 0.0029 | yes | 2091 |
| both losses vs labels only | B | ndcg@10 | all | 6/st6_both_d25 | 6/st6_labels_only_d25 | exploratory | +0.0100 [+0.0058, +0.0144] | 0.0001 |  | 0.0040 | yes | 2091 |
| both losses vs labels only | A | ndcg@10 | all | 6/st6_both | 6/st6_labels_only | exploratory | +0.0140 [+0.0097, +0.0184] | 0.0001 |  | 0.0019 | yes | 2091 |
| both losses vs labels, same start | B | ndcg@10 | all | 6/st6_both_d25 | 6/st6_labels_tinit_d25 | exploratory | +0.0071 [+0.0043, +0.0100] | 0.0001 |  | 0.0040 | yes | 2091 |
| both losses vs labels, same start | A | ndcg@10 | all | 6/st6_both | 6/st6_labels_tinit | exploratory | +0.0071 [+0.0042, +0.0102] | 0.0001 |  | 0.0044 | yes | 2091 |
| distillation recipe vs labels only | B | ndcg@10 | all | 6t/fused_student_torch | 6c/labels_only_torch | exploratory | +0.0074 [+0.0043, +0.0105] | 0.0001 |  | 0.0018 | yes | 2091 |
| distillation recipe vs labels only | A | ndcg@10 | all | 6t/fused_student_torch | 6c/labels_only_torch | exploratory | +0.0097 [+0.0066, +0.0131] | 0.0001 |  | 0.0022 | yes | 2091 |
| fused self vs tuned BM25 | B | ndcg@10 | all | 4f/self | 1/bm25_tuned | exploratory | +0.0611 [+0.0534, +0.0687] | 0.0001 |  | 0.0014 | yes | 2091 |
| fused self vs zero-shot bi-encoder | B | ndcg@10 | all | 4f/self | 2/bge_zero_torch | exploratory | +0.0806 [+0.0731, +0.0883] | 0.0001 |  | 0.0014 | yes | 2091 |
| logit loss vs labels, same start | B | ndcg@10 | all | 6/st6_logits_d25 | 6/st6_labels_tinit_d25 | exploratory | +0.0053 [+0.0026, +0.0080] | 0.0002 |  | 0.0040 | yes | 2091 |
| logit loss vs labels, same start | A | ndcg@10 | all | 6/st6_logits | 6/st6_labels_tinit | exploratory | +0.0064 [+0.0035, +0.0094] | 0.0001 |  | 0.0044 | yes | 2091 |
| ranking loss vs labels, same start | B | ndcg@10 | all | 6/st6_ranking_d25 | 6/st6_labels_tinit_d25 | exploratory | +0.0072 [+0.0045, +0.0100] | 0.0001 |  | 0.0046 | yes | 2091 |
| ranking loss vs labels, same start | A | ndcg@10 | all | 6/st6_ranking | 6/st6_labels_tinit | exploratory | +0.0075 [+0.0048, +0.0103] | 0.0001 |  | 0.0044 | yes | 2091 |
| self vs bm25 negatives | B | ndcg@10 | all | 4d/self | 4d/bm25 | exploratory | +0.0164 [+0.0135, +0.0193] | 0.0001 |  | 0.0042 | yes | 2091 |
| self vs bm25 negatives | A | ndcg@10 | all | 4d/self | 4d/bm25 | exploratory | +0.0000 [-0.0020, +0.0020] | 0.9941 |  | 0.0017 (delta inside) | yes | 2091 |
| served vs PyTorch, reranker | B | ndcg@10 | all | 3/bm25_minilm | 3/bm25_minilm_torch | exploratory | -0.0012 [-0.0028, +0.0003] | 0.1256 |  |  | yes | 2091 |
| served vs PyTorch, reranker | A | ndcg@10 | all | 3/bm25_minilm | 3/bm25_minilm_torch | exploratory | -0.0004 [-0.0021, +0.0013] | 0.6211 |  |  | yes | 2091 |
| served vs PyTorch, student | B | ndcg@10 | all | 6/fused_student | 6t/fused_student_torch | exploratory | -0.0013 [-0.0024, -0.0002] | 0.0146 |  | 0.0022 (delta inside) | yes | 2091 |
| served vs exact PyTorch, dense | B | ndcg@10 | all | 2/bge_zero | 2/bge_zero_torch | exploratory | -0.0000 [-0.0008, +0.0007] | 0.9386 |  |  | yes | 2091 |
| served vs exact PyTorch, dense | A | ndcg@10 | all | 2/bge_zero | 2/bge_zero_torch | exploratory | -0.0001 [-0.0004, +0.0002] | 0.6036 |  |  | yes | 2091 |
| start from teacher vs public checkpoint | B | ndcg@10 | all | 6/st6_labels_tinit_d25 | 6/st6_labels_only_d25 | exploratory | +0.0029 [-0.0001, +0.0060] | 0.0640 |  | 0.0040 (delta inside) | yes | 2091 |
| start from teacher vs public checkpoint | A | ndcg@10 | all | 6/st6_labels_tinit | 6/st6_labels_only | exploratory | +0.0069 [+0.0037, +0.0100] | 0.0001 |  | 0.0044 | yes | 2091 |
| teacher scores vs labels, same start | B | ndcg@10 | all | 6t/both_losses_torch | 6c/labels_tinit_torch | exploratory | +0.0030 [+0.0011, +0.0049] | 0.0023 |  | 0.0017 | yes | 2091 |
| teacher scores vs labels, same start | A | ndcg@10 | all | 6t/both_losses_torch | 6c/labels_tinit_torch | exploratory | +0.0015 [-0.0005, +0.0036] | 0.1494 |  | 0.0009 | yes | 2091 |
| text: + bullets vs title + brand | B | ndcg@10 | all | 5/teacher_bullets_d25 | 5/teacher_d25 | exploratory | +0.0084 [+0.0044, +0.0125] | 0.0002 |  | 0.0039 | yes | 2091 |
| text: + bullets vs title + brand | A | ndcg@10 | all | 5/teacher_bullets | 5/teacher | exploratory | +0.0133 [+0.0093, +0.0174] | 0.0001 |  | 0.0030 | yes | 2091 |
| text: title + brand vs title | B | ndcg@10 | all | 5/teacher_d25 | 5/teacher_title_d25 | exploratory | +0.0033 [+0.0003, +0.0064] | 0.0306 |  | 0.0020 | yes | 2091 |
| text: title + brand vs title | A | ndcg@10 | all | 5/teacher | 5/teacher_title | exploratory | +0.0030 [+0.0000, +0.0060] | 0.0448 |  | 0.0030 | yes | 2091 |
| tuned BM25 vs zero-shot dense | B | ndcg@10 | all | 1/bm25_tuned | 2/bge_zero_torch | exploratory | +0.0195 [+0.0097, +0.0293] | 0.0005 |  |  | yes | 2091 |
| tuned BM25 vs zero-shot dense | B | ndcg@10_condensed | all | 1/bm25_tuned | 2/bge_zero_torch | exploratory | -0.0398 [-0.0505, -0.0293] | 0.0001 |  |  | no | 2091 |
| tuned BM25 vs zero-shot dense | A | ndcg@10 | all | 1/bm25_tuned | 2/bge_zero_torch | exploratory | -0.0278 [-0.0355, -0.0200] | 0.0001 |  |  | no | 2091 |
| unlabelled candidates vs judged only | B | ndcg@10 | all | 6/st6_cand_d25 | 6/st6_both_d25 | exploratory | +0.0031 [+0.0012, +0.0050] | 0.0023 |  | 0.0040 (delta inside) | yes | 2091 |
| unlabelled candidates vs judged only | A | ndcg@10 | all | 6/st6_cand | 6/st6_both | exploratory | +0.0023 [+0.0001, +0.0045] | 0.0429 |  | 0.0017 | yes | 2091 |
| unlabelled candidates vs labels only | B | ndcg@10 | all | 6/st6_cand_d25 | 6/st6_labels_only_d25 | exploratory | +0.0131 [+0.0084, +0.0179] | 0.0001 |  | 0.0020 | yes | 2091 |
| unlabelled candidates vs labels only | A | ndcg@10 | all | 6/st6_cand | 6/st6_labels_only | exploratory | +0.0163 [+0.0113, +0.0214] | 0.0001 |  | 0.0019 | yes | 2091 |
