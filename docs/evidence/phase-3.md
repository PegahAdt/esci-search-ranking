# Phase 3 evidence

Commit f2f6bc6, 2026-12-21.

## `python scripts/latency_table.py v0  # table`

| System | Clients | Mean ms | p50 | p95 | p99 | QPS | CPU s/query | RSS GB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bm25.t1 | 1 | 4 | 3 | 5 | 6 | 275.3 | 0.003 | 0.60 |
| bm25.t1 | 5 | 11 | 10 | 16 | 19 | 471.2 | 0.004 | 0.70 |
| bm25.t1 | 10 | 25 | 24 | 37 | 44 | 397.3 | 0.005 | 0.86 |
| bm25.t1 | 25 | 60 | 58 | 79 | 126 | 415.8 | 0.004 | 1.06 |
| bm25.t1 | sustainable |  |  |  |  | 424.1 | US$0.00026 per 1k (projected) |  |
| bm25_ce.t1 | 1 | 270 | 265 | 381 | 470 | 3.7 | 0.267 | 0.78 |
| bm25_ce.t1 | 5 | 391 | 375 | 648 | 836 | 12.7 | 0.306 | 1.07 |
| bm25_ce.t1 | 10 | 813 | 782 | 1393 | 1796 | 12.1 | 0.316 | 1.39 |
| bm25_ce.t1 | 25 | 2055 | 2007 | 3330 | 4001 | 11.6 | 0.319 | 2.07 |
| bm25_ce.t1 | sustainable |  |  |  |  | 10.2 | US$0.011 per 1k (projected) |  |
| bm25_ce.t4 | 1 | 237 | 238 | 324 | 352 | 4.2 | 0.457 | 0.79 |
| bm25_ce.t4 | 5 | 434 | 431 | 635 | 700 | 11.4 | 0.341 | 1.06 |
| bm25_ce.t4 | 10 | 875 | 870 | 1317 | 1544 | 11.2 | 0.342 | 1.38 |
| bm25_ce.t4 | 25 | 2107 | 2023 | 3238 | 3892 | 11.4 | 0.326 | 2.13 |
| bm25_ce.t4 | sustainable |  |  |  |  | 9.1 | US$0.012 per 1k (projected) |  |
| dense.t1 | 1 | 13 | 13 | 15 | 16 | 76.0 | 0.013 | 1.77 |
| dense.t1 | 5 | 22 | 21 | 34 | 41 | 225.7 | 0.016 | 1.79 |
| dense.t1 | 10 | 44 | 43 | 72 | 89 | 226.0 | 0.016 | 1.80 |
| dense.t1 | 25 | 110 | 105 | 180 | 220 | 227.3 | 0.016 | 1.84 |
| dense.t1 | sustainable |  |  |  |  | 204.6 | US$0.00053 per 1k (projected) |  |

## `cat $ESCI_WORK/runs/gate_harmless/comment.md  # table`

### Regression gate: passed

Judged pool (Protocol A) unless stated, fixed dev subset, INT8 model.

| Check | Reference | This change | Rule | Result |
| --- | --- | --- | --- | --- |
| nDCG@10 vs committed baseline | 0.7142 | 0.7142 | drop <= 0.005 | pass |
| nDCG@10 vs base branch | 0.7142 | 0.7142 | drop <= 0.005 | pass |
| Search nDCG@10, small catalogue vs committed baseline | 0.5487 | 0.5487 | drop <= 0.005 | pass |
| Search nDCG@10, small catalogue vs base branch | 0.5487 | 0.5487 | drop <= 0.005 | pass |
| bm25 alone, Recall@100 vs committed baseline | 0.7714 | 0.7714 | drop <= 0.005 | pass |
| bm25 alone, Recall@100 vs base branch | 0.7714 | 0.7714 | drop <= 0.005 | pass |
| dense alone, Recall@100 vs committed baseline | 0.8477 | 0.8477 | drop <= 0.005 | pass |
| dense alone, Recall@100 vs base branch | 0.8477 | 0.8477 | drop <= 0.005 | pass |
| Irrelevant@5 vs base branch | 0.1178 | 0.1178 | no rise | pass |
| p95 latency, ms, vs base branch | 324.3565 | 325.7062 | rise <= 15% | pass |

## `cat $ESCI_WORK/runs/gate_broken-segment-ids/comment.md  # table`

### Regression gate: FAILED

Judged pool (Protocol A) unless stated, fixed dev subset, INT8 model.

| Check | Reference | This change | Rule | Result |
| --- | --- | --- | --- | --- |
| nDCG@10 vs committed baseline | 0.7142 | 0.6963 | drop <= 0.005 | **fail** |
| nDCG@10 vs base branch | 0.7142 | 0.6963 | drop <= 0.005 | **fail** |
| Search nDCG@10, small catalogue vs committed baseline | 0.5487 | 0.4945 | drop <= 0.005 | **fail** |
| Search nDCG@10, small catalogue vs base branch | 0.5487 | 0.4945 | drop <= 0.005 | **fail** |
| bm25 alone, Recall@100 vs committed baseline | 0.7714 | 0.7714 | drop <= 0.005 | pass |
| bm25 alone, Recall@100 vs base branch | 0.7714 | 0.7714 | drop <= 0.005 | pass |
| dense alone, Recall@100 vs committed baseline | 0.8477 | 0.8477 | drop <= 0.005 | pass |
| dense alone, Recall@100 vs base branch | 0.8477 | 0.8477 | drop <= 0.005 | pass |
| Irrelevant@5 vs base branch | 0.1178 | 0.1154 | no rise | pass |
| p95 latency, ms, vs base branch | 375.2258 | 355.9615 | rise <= 15% | pass |

## `cat $ESCI_WORK/runs/gate_broken-retrieval/comment.md  # table`

### Regression gate: FAILED

Judged pool (Protocol A) unless stated, fixed dev subset, INT8 model.

| Check | Reference | This change | Rule | Result |
| --- | --- | --- | --- | --- |
| nDCG@10 vs committed baseline | 0.7142 | 0.7142 | drop <= 0.005 | pass |
| nDCG@10 vs base branch | 0.7142 | 0.7142 | drop <= 0.005 | pass |
| Search nDCG@10, small catalogue vs committed baseline | 0.5487 | 0.5470 | drop <= 0.005 | pass |
| Search nDCG@10, small catalogue vs base branch | 0.5487 | 0.5470 | drop <= 0.005 | pass |
| bm25 alone, Recall@100 vs committed baseline | 0.7714 | 0.0653 | drop <= 0.005 | **fail** |
| bm25 alone, Recall@100 vs base branch | 0.7714 | 0.0653 | drop <= 0.005 | **fail** |
| dense alone, Recall@100 vs committed baseline | 0.8477 | 0.8477 | drop <= 0.005 | pass |
| dense alone, Recall@100 vs base branch | 0.8477 | 0.8477 | drop <= 0.005 | pass |
| Irrelevant@5 vs base branch | 0.1178 | 0.1178 | no rise | pass |
| p95 latency, ms, vs base branch | 376.7614 | 360.7421 | rise <= 15% | pass |

## `sacct -j 12280202,12280205,12280208 -X -o JobID,State,ExitCode,Elapsed`

```
JobID             State ExitCode    Elapsed 
------------ ---------- -------- ---------- 
12280202      COMPLETED      0:0   00:10:00 
12280205         FAILED      1:0   00:09:58 
12280208         FAILED      1:0   00:10:31 
```

## `grep -hE 'largest output difference' $ESCI_WORK/runs/esci-cpu-*.out | sort -u`

```
bi_self_s0 model.fp32.onnx 437 MB, largest output difference 0.00000
bi_self_s0 model.int8.onnx 110 MB, largest output difference 0.02048
```

## `ranking-eval report --split dev | grep -E 'served|int8|torch' | cut -c1-260 | head -20`

| 2 bge_zero_torch | PyTorch, exact search | 1 | 0.7286 [0.7194, 0.7375] | 0.8372 [0.8305, 0.8436] | 0.7767 [0.7690, 0.7842] | 0.7823 [0.7682, 0.7960] | 0.6695 [0.6490, 0.6891] | 0.1047 [0.0958, 0.1139] |
| 2 bge_zero | served: INT8 ONNX, HNSW-SQ8 | 1 | 0.7274 [0.7181, 0.7363] | 0.8372 [0.8306, 0.8437] | 0.7760 [0.7683, 0.7835] | 0.7817 [0.7675, 0.7953] | 0.6676 [0.6471, 0.6872] | 0.1044 [0.0956, 0.1135] |
| 3 bm25_minilm_torch | PyTorch, depth 50 | 1 | 0.7150 [0.7062, 0.7236] | 0.8317 [0.8252, 0.8379] | 0.7637 [0.7561, 0.7711] | 0.7809 [0.7665, 0.7947] | 0.6667 [0.6456, 0.6863] | 0.1174 [0.1079, 0.1272] |
| 3 bm25_minilm | served: INT8 ONNX, HNSW-SQ8 | 1 | 0.7145 [0.7056, 0.7233] | 0.8318 [0.8252, 0.8381] | 0.7634 [0.7558, 0.7708] | 0.7800 [0.7658, 0.7939] | 0.6662 [0.6456, 0.6863] | 0.1174 [0.1080, 0.1271] |
| x bm25_bge_zero_rrf | served: INT8 ONNX, HNSW-SQ8 | 1 | 0.7235 [0.7144, 0.7323] | 0.8346 [0.8280, 0.8411] | 0.7708 [0.7631, 0.7785] | 0.7794 [0.7654, 0.7929] | 0.6638 [0.6437, 0.6834] | 0.1096 [0.1005, 0.1192] |
| x bm25_bge_zero_rrf_minilm | served: INT8 ONNX, HNSW-SQ8 | 1 | 0.7145 [0.7056, 0.7233] | 0.8318 [0.8252, 0.8381] | 0.7634 [0.7558, 0.7708] | 0.7800 [0.7658, 0.7939] | 0.6662 [0.6456, 0.6863] | 0.1174 [0.1080, 0.1271] |
| 2 bge_zero_torch | PyTorch, exact search | 1 | 0.2654 [0.2540, 0.2771] | 0.2685 [0.2575, 0.2797] | 0.5894 [0.5774, 0.6016] | 0.5301 [0.5152, 0.5458] | 0.6079 [0.5931, 0.6229] | 0.4141 [0.3960, 0.4323] | 0.3161 [0.2960, 0.3357] | 0.0214 [0.0181, 0.0250] | 0.6
| 2 bge_zero | served: INT8 ONNX, HNSW-SQ8 | 1 | 0.2612 [0.2498, 0.2728] | 0.2643 [0.2531, 0.2756] | 0.5835 [0.5712, 0.5959] | 0.5230 [0.5080, 0.5391] | 0.6003 [0.5854, 0.6159] | 0.4081 [0.3899, 0.4262] | 0.3123 [0.2922, 0.3324] | 0.0199 [0.0166, 0.0233] | 0.6
| 3 bm25_minilm_torch | PyTorch, depth 50 | 1 | 0.3041 [0.2917, 0.3165] | 0.3072 [0.2953, 0.3191] | 0.5542 [0.5414, 0.5671] | 0.5045 [0.4887, 0.5202] | 0.5743 [0.5586, 0.5902] | 0.4734 [0.4546, 0.4923] | 0.3745 [0.3534, 0.3955] | 0.0293 [0.0249, 0.0338] | 0.61
| 3 bm25_minilm | served: INT8 ONNX, HNSW-SQ8 | 1 | 0.3029 [0.2906, 0.3152] | 0.3063 [0.2945, 0.3183] | 0.5531 [0.5403, 0.5660] | 0.5045 [0.4887, 0.5202] | 0.5743 [0.5586, 0.5902] | 0.4728 [0.4540, 0.4918] | 0.3759 [0.3553, 0.3974] | 0.0289 [0.0245, 0.0335] | 
| x bm25_bge_zero_rrf | served: INT8 ONNX, HNSW-SQ8 | 1 | 0.2964 [0.2845, 0.3084] | 0.3005 [0.2890, 0.3121] | 0.6106 [0.5988, 0.6225] | 0.5820 [0.5667, 0.5974] | 0.6567 [0.6422, 0.6716] | 0.4551 [0.4368, 0.4733] | 0.3515 [0.3314, 0.3716] | 0.0277 [0.0236, 0.03
| x bm25_bge_zero_rrf_minilm | served: INT8 ONNX, HNSW-SQ8 | 1 | 0.3149 [0.3025, 0.3271] | 0.3185 [0.3065, 0.3303] | 0.6116 [0.6000, 0.6233] | 0.5820 [0.5667, 0.5974] | 0.6567 [0.6422, 0.6716] | 0.4794 [0.4609, 0.4978] | 0.3716 [0.3510, 0.3926] | 0.0297 [0.025
| served vs PyTorch, reranker | B | ndcg@10 | all | 3/bm25_minilm | 3/bm25_minilm_torch | exploratory | -0.0012 [-0.0028, +0.0003] | 0.1256 |  |  | yes | 2091 |
| served vs PyTorch, reranker | A | ndcg@10 | all | 3/bm25_minilm | 3/bm25_minilm_torch | exploratory | -0.0004 [-0.0021, +0.0013] | 0.6211 |  |  | yes | 2091 |
| served vs exact PyTorch, dense | B | ndcg@10 | all | 2/bge_zero | 2/bge_zero_torch | exploratory | -0.0042 [-0.0064, -0.0021] | 0.0004 |  |  | no | 2091 |
| served vs exact PyTorch, dense | A | ndcg@10 | all | 2/bge_zero | 2/bge_zero_torch | exploratory | -0.0012 [-0.0027, +0.0003] | 0.1342 |  |  | yes | 2091 |

## `cat $ESCI_WORK/runs/loadtest/v0.bm25_ce.t1.json | python -c 'import json,sys; d=json.load(sys.stdin); print({k:v for k,v in d.items() if k!="rows"})'`

```
{'label': 'bm25_ce threads=1', 'health': {'status': 'ok', 'system': 'bm25_ce', 'products': 1215854}, 'client_host': 'fc30556', 'url': 'http://fc30554:22211', 'git_commit': 'ef878c535d3801f12b4a11f65cd205dc1fd4076d', 'job': '12182211'}
```
