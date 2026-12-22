# Phase 4 evidence

Commit d2a6a12, 2026-12-21.

## `sed -n '4,$p' docs/ABLATIONS.md  # tables`

All numbers are on dev and are generated from the results store. Each cell is the seed-averaged value with a 95% bootstrap interval over queries. Two arms whose difference lies inside the seed spread are reported as no effect. Arms were compared, and settings chosen, on this same split, so the winners look slightly better here than they are. Test decides.

## Negatives and the Substitute label (bi-encoder alone)

Protocol A, judged pool:

| System | Seeds | ndcg@10 | ndcg_full |
| --- | --- | --- | --- |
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

## Comparisons

| Comparison | Protocol | Metric | Slice | a | b | Kind | a - b [95% CI] | p | p adjusted | Seed spread | Lower bound > -0.005 | Queries |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Substitute as negative vs excluded | B | ndcg@10 | all | 4d/bm25_subneg | 4d/bm25 | exploratory | +0.0025 [+0.0001, +0.0049] | 0.0413 |  | 0.0042 (delta inside: no effect) | yes | 2091 |
| Substitute weak positive vs excluded | B | ndcg@10 | all | 4d/bm25_weak | 4d/bm25 | exploratory | -0.0067 [-0.0092, -0.0041] | 0.0001 |  | 0.0042 | no | 2091 |
| bm25 vs in-batch negatives | B | ndcg@10 | all | 4d/bm25 | 4d/in_batch | exploratory | +0.0003 [-0.0042, +0.0047] | 0.9083 |  | 0.0042 (delta inside: no effect) | yes | 2091 |
| bm25 vs in-batch negatives | A | ndcg@10 | all | 4d/bm25 | 4d/in_batch | exploratory | +0.0178 [+0.0142, +0.0214] | 0.0001 |  | 0.0029 | yes | 2091 |
| fused self vs tuned BM25 | B | ndcg@10 | all | 4f/self | 1/bm25_tuned | exploratory | +0.0611 [+0.0534, +0.0687] | 0.0001 |  | 0.0014 | yes | 2091 |
| fused self vs zero-shot bi-encoder | B | ndcg@10 | all | 4f/self | 2/bge_zero | exploratory | +0.0849 [+0.0772, +0.0928] | 0.0001 |  | 0.0014 | yes | 2091 |
| self vs bm25 negatives | B | ndcg@10 | all | 4d/self | 4d/bm25 | exploratory | +0.0164 [+0.0135, +0.0193] | 0.0001 |  | 0.0042 | yes | 2091 |
| self vs bm25 negatives | A | ndcg@10 | all | 4d/self | 4d/bm25 | exploratory | +0.0000 [-0.0020, +0.0020] | 0.9941 |  | 0.0017 (delta inside: no effect) | yes | 2091 |
| served vs PyTorch, reranker | B | ndcg@10 | all | 3/bm25_minilm | 3/bm25_minilm_torch | exploratory | -0.0012 [-0.0028, +0.0003] | 0.1256 |  |  | yes | 2091 |
| served vs PyTorch, reranker | A | ndcg@10 | all | 3/bm25_minilm | 3/bm25_minilm_torch | exploratory | -0.0004 [-0.0021, +0.0013] | 0.6211 |  |  | yes | 2091 |
| served vs exact PyTorch, dense | B | ndcg@10 | all | 2/bge_zero | 2/bge_zero_torch | exploratory | -0.0042 [-0.0064, -0.0021] | 0.0004 |  |  | no | 2091 |
| served vs exact PyTorch, dense | A | ndcg@10 | all | 2/bge_zero | 2/bge_zero_torch | exploratory | -0.0012 [-0.0027, +0.0003] | 0.1342 |  |  | yes | 2091 |
| tuned BM25 vs zero-shot dense | B | ndcg@10 | all | 1/bm25_tuned | 2/bge_zero | exploratory | +0.0238 [+0.0138, +0.0336] | 0.0001 |  |  | yes | 2091 |
| tuned BM25 vs zero-shot dense | B | ndcg@10_condensed | all | 1/bm25_tuned | 2/bge_zero | exploratory | -0.0340 [-0.0450, -0.0228] | 0.0001 |  |  | no | 2091 |
| tuned BM25 vs zero-shot dense | A | ndcg@10 | all | 1/bm25_tuned | 2/bge_zero | exploratory | -0.0266 [-0.0344, -0.0188] | 0.0001 |  |  | no | 2091 |

## `ls results/fusion_tuning_*.csv`

```
results/fusion_tuning_bi_bm25_s0.csv
results/fusion_tuning_bi_bm25_subneg_s0.csv
results/fusion_tuning_bi_bm25_weak_s0.csv
results/fusion_tuning_bi_inbatch_s0.csv
results/fusion_tuning_bi_self_s0.csv
```

## `sacct -j 12277761,12277766,12277770,12289928 -X -o JobID,JobName,State,Elapsed`

```
JobID           JobName      State    Elapsed 
------------ ---------- ---------- ---------- 
12277761       esci-gpu  COMPLETED   00:18:34 
12277766       esci-gpu  COMPLETED   00:17:25 
12277770       esci-cpu  COMPLETED   00:04:28 
12289928       esci-cpu  COMPLETED   00:01:02 
```

## `tail -n 14 $ESCI_WORK/runs/esci-cpu-12289928.out | cut -c1-70`

```
job 12289928 commit 300f46f7956193156535b89b6ed8d72a2963a89b cmd: /pro
0 tests/test_gate_compare.py ............                             
0 packages/ranking-eval/tests/test_metrics.py ..........              
0 packages/ranking-eval/tests/test_stats.py .......                   
0 tests/test_render_docs.py ...                                       
0 packages/ranking-eval/tests/test_store.py .                         
0 packages/ranking-eval/tests/test_store_and_cli.py .......           
0 tests/test_core.py ........                                         
0 tests/test_training.py ..........                                   
0 tests/test_serving.py -- Docs: https://docs.pytest.org/en/stable/how
```

## `scripts/gpu_hours.sh`

```
7.35 GPU-hours of 40
```
