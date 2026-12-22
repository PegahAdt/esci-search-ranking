# Phase 5 evidence

Commit 00b46c8, 2026-12-21.

## `sed -n '/## Teacher and product/,/## Rerank depth/p' docs/ABLATIONS.md  # tables`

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

## `python3 -c "import sqlite3;d=sqlite3.connect('file:results/results.sqlite?mode=ro',uri=True);[print(*r,sep=' | ') for r in d.execute(\"select name,protocol,metric,round(delta,4),round(lo,4),round(hi,4),round(p,4),round(seed_spread,4) from comparisons where split='dev' and slice='all' and (name like '6 vs 5' or name like '%teacher%' or name like '%recipe%' or name like 'served%') order by name,protocol\")]"`

```
6 vs 5 | A | ndcg@10 | -0.0124 | -0.0158 | -0.0089 | 0.0001 | 0.0031
6 vs 5 | B | irrelevant@5 | -0.0003 | -0.0018 | 0.0012 | 0.7 | 0.0011
6 vs 5 | B | ndcg@10 | -0.0103 | -0.0137 | -0.0069 | 0.0001 | 0.0022
6 vs 5 | B | ndcg@10_condensed | -0.0026 | -0.0043 | -0.0009 | 0.0022 | 0.0007
distillation recipe vs labels only | A | ndcg@10 | 0.0097 | 0.0066 | 0.0131 | 0.0001 | 0.0022
distillation recipe vs labels only | B | ndcg@10 | 0.0074 | 0.0043 | 0.0105 | 0.0001 | 0.0018
served vs PyTorch, reranker | A | ndcg@10 | -0.0004 | -0.0021 | 0.0013 | 0.6211 | None
served vs PyTorch, reranker | B | ndcg@10 | -0.0012 | -0.0028 | 0.0003 | 0.1256 | None
served vs PyTorch, student | B | ndcg@10 | -0.0013 | -0.0024 | -0.0002 | 0.0146 | 0.0022
served vs exact PyTorch, dense | A | ndcg@10 | -0.0001 | -0.0004 | 0.0002 | 0.6036 | None
served vs exact PyTorch, dense | B | ndcg@10 | 0.0 | -0.0008 | 0.0007 | 0.9386 | None
start from teacher vs public checkpoint | A | ndcg@10 | 0.0069 | 0.0037 | 0.01 | 0.0001 | 0.0044
start from teacher vs public checkpoint | B | ndcg@10 | 0.0029 | -0.0001 | 0.006 | 0.064 | 0.004
teacher scores vs labels, same start | A | ndcg@10 | 0.0015 | -0.0005 | 0.0036 | 0.1494 | 0.0009
teacher scores vs labels, same start | B | ndcg@10 | 0.003 | 0.0011 | 0.0049 | 0.0023 | 0.0017
```

## `python scripts/facts.py calibration  # table`

| Topic | Name | Value | Unit | Context |
| --- | --- | --- | --- | --- |
| calibration | dev, fitted on policy | isotonic | Brier | 0.2026 | score | plain_logits_s0, judged pool, dev, fitted on policy; mean over queries, 95% CI 0.1989 to 0.2062 |
| calibration | dev, fitted on policy | isotonic | ECE | 0.01153 | share | plain_logits_s0, judged pool, dev, fitted on policy, 95% CI 0.0088 to 0.0189 |
| calibration | dev, fitted on policy | temperature | Brier | 0.2036 | score | plain_logits_s0, judged pool, dev, fitted on policy; mean over queries, 95% CI 0.2000 to 0.2072 |
| calibration | dev, fitted on policy | temperature | ECE | 0.02434 | share | plain_logits_s0, judged pool, dev, fitted on policy, 95% CI 0.0177 to 0.0332 |
| calibration | dev, fitted on policy | uncalibrated | Brier | 0.2077 | score | plain_logits_s0, judged pool, dev, fitted on policy; mean over queries, 95% CI 0.2033 to 0.2121 |
| calibration | dev, fitted on policy | uncalibrated | ECE | 0.05847 | share | plain_logits_s0, judged pool, dev, fitted on policy, 95% CI 0.0510 to 0.0661 |
| calibration | policy, cross-fitted | isotonic | Brier | 0.2043 | score | plain_logits_s0, judged pool, policy, cross-fitted; mean over queries, 95% CI 0.2014 to 0.2072 |
| calibration | policy, cross-fitted | isotonic | ECE | 0.006496 | share | plain_logits_s0, judged pool, policy, cross-fitted, 95% CI 0.0066 to 0.0137 |
| calibration | policy, cross-fitted | temperature | Brier | 0.2049 | score | plain_logits_s0, judged pool, policy, cross-fitted; mean over queries, 95% CI 0.2020 to 0.2077 |
| calibration | policy, cross-fitted | temperature | ECE | 0.0225 | share | plain_logits_s0, judged pool, policy, cross-fitted, 95% CI 0.0172 to 0.0300 |
| calibration | policy, cross-fitted | uncalibrated | Brier | 0.2092 | score | plain_logits_s0, judged pool, policy, cross-fitted; mean over queries, 95% CI 0.2056 to 0.2128 |
| calibration | policy, cross-fitted | uncalibrated | ECE | 0.05774 | share | plain_logits_s0, judged pool, policy, cross-fitted, 95% CI 0.0522 to 0.0642 |
| calibration | temperature | 1.43 | ratio | fitted on all of policy |

## `python scripts/latency_table.py final  # table`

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

## `grep -E '^[01] ' $ESCI_WORK/runs/esci-cpu-12306000.out`

```
0 tests/test_gate_compare.py ............                                                             [100%]
0 packages/ranking-eval/tests/test_store.py .                                                                        [100%]
0 packages/ranking-eval/tests/test_metrics.py ..........                                                               [100%]
0 packages/ranking-eval/tests/test_readme.py ..                                                                       [100%]
0 tests/test_gate_files_check.py .......                                                                  [100%]
0 packages/ranking-eval/tests/test_stats.py .......                                                                  [100%]
0 tests/test_loadtest_variant.py .                                                                        [100%]
0 packages/ranking-eval/tests/test_store_and_cli.py .......                                                                  [100%]
0 tests/test_render_docs.py ...                                                                      [100%]
0 tests/test_preflight.py ...                                                                      [100%]
0 tests/test_core.py ........                                                                 [100%]
0 tests/test_training.py ..........                                                               [100%]
0 tests/test_serving.py -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
```
