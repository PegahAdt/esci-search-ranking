<!-- Generated from docs/templates/REPORT.md by scripts/render_docs.py. Do not edit. -->
# Product search on ESCI: what retrieval, distillation and routing buy, measured

## 1. The question

Can a small team build product search that is clearly better than strong cheap baselines, serve it on CPU within a latency budget, and know how sure it is of each claim? This project answers that on the Amazon Shopping Queries Dataset (ESCI), US English: 15,665 training queries, 8,956 test queries and 1,215,854 products.

The system has four parts:

1. **Retrieve:** tuned BM25 and a fine-tuned bi-encoder, fused with reciprocal rank fusion.
2. **Rerank:** the top of the list, with a cross-encoder distilled from a larger teacher.
3. **Route:** a gate that decides per query whether reranking is worth its cost.
4. **Serve:** on 4 CPU cores, with a 500 ms p95 budget at 5 concurrent clients.

The measurement is the main deliverable. A negative result, measured properly, counts.

## 2. How we measured

**Labels.** ESCI labels each judged product of a query as Exact, Substitute, Complement or Irrelevant. We use gains of 1, 0.1, 0.01 and 0, and nDCG@10 as the primary metric.

**Two protocols, never mixed.**

- **Protocol A** ranks only the products labelled for a query, a median of 16 per dev query. Even a random order scores 0.5777 [0.5740, 0.5814] on test, so it measures ordering among plausible products, not search.
- **Protocol B** searches the whole catalogue and scores the top 200. Products nobody labelled count as 0. Labelling more of them could move nDCG@10 up or down, because the ideal ranking changes too. The metric rewards systems that return the products Amazon's search returned when the labels were made. Each Protocol B number therefore has two companions: the unlabelled share of the top 10, and nDCG@10 computed on labelled products only ("condensed").

The primary comparisons use Protocol B, because search is what is served (D04).

**Statistics.**

- Every value has a 95% bootstrap interval over queries.
- Comparisons are paired by query. They report the difference with its interval and a sign-flip permutation p-value.
- Systems trained with three seeds are averaged per query first. The seed-to-seed range is printed beside each difference: a difference inside it is reported as no effect.
- "As good as" means non-inferior with a margin of 0.005 nDCG@10: the lower end of the interval is above −0.005.
- Slice tests are corrected together with Benjamini-Hochberg.

**Splits.** Splits are by query: train, dev for every choice, policy for fitting the gate and the calibration, and the official test split. The harness refuses test without a flag and a written reason, and logs every access. Test was evaluated once, by `scripts/final_systems.sh`, after the plan was committed in `docs/PREREGISTRATION.md` and tagged `freeze`. The same script had run on dev first. A checksum list makes sure the models are the ones frozen. After the run, test was read once more, to count test queries that nearly repeat a train query (15 when word order is ignored). This was not pre-registered and changed nothing (D30).

## 3. Systems

| # | System | What it adds |
| --- | --- | --- |
| 0 | Random order | the floor, and a check of the harness |
| 1 | BM25, k1 and b tuned on dev over 184 settings | the baseline that must be respected |
| 2 | BGE-base bi-encoder, off the shelf | what is free |
| 3 | BM25 + MiniLM-L12 cross-encoder, off the shelf | the strong cheap baseline, with its own tuned depth |
| 4 | BM25 fused with our fine-tuned BGE | first contribution |
| 5 | 4 + ELECTRA-base teacher, fine-tuned | quality ceiling, too slow to serve |
| 6 | 4 + 6-layer student distilled from 5, top 25 | the deployed system |
| 7 | 6 + gate | the trade-off |

All servable systems are measured as served: ONNX models (INT8 for the rerankers), a FAISS HNSW index and the same code path as the API, not the PyTorch checkpoints.

## 4. Results on test

| System | Seeds | ndcg@10 | ndcg@10_condensed | recall@100 | irrelevant@5 | unjudged@10 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 bm25_top50_shuffled | 3 | 0.0924 [0.0902, 0.0947] | 0.4357 [0.4296, 0.4417] | 0.4300 [0.4225, 0.4373] | 0.0132 [0.0122, 0.0142] | 0.8610 [0.8577, 0.8645] |
| 1 bm25_tuned | 1 | 0.2870 [0.2811, 0.2929] | 0.5504 [0.5443, 0.5564] | 0.5010 [0.4932, 0.5086] | 0.0273 [0.0254, 0.0293] | 0.6980 [0.6920, 0.7041] |
| 2 bge_zero | 1 | 0.2725 [0.2668, 0.2784] | 0.5902 [0.5843, 0.5964] | 0.5266 [0.5191, 0.5341] | 0.0189 [0.0174, 0.0205] | 0.7296 [0.7240, 0.7351] |
| 3 bm25_minilm_tuned | 1 | 0.3067 [0.3006, 0.3127] | 0.5554 [0.5493, 0.5613] | 0.5010 [0.4932, 0.5086] | 0.0276 [0.0257, 0.0296] | 0.6791 [0.6731, 0.6853] |
| 4 fused | 3 | 0.3402 [0.3341, 0.3464] | 0.6567 [0.6512, 0.6624] | 0.6266 [0.6194, 0.6338] | 0.0217 [0.0201, 0.0233] | 0.6689 [0.6629, 0.6748] |
| 5 fused_teacher | 3 | 0.3609 [0.3547, 0.3672] | 0.6666 [0.6611, 0.6723] | 0.6266 [0.6194, 0.6338] | 0.0189 [0.0174, 0.0204] | 0.6623 [0.6563, 0.6682] |
| 6 fused_student | 3 | 0.3525 [0.3464, 0.3586] | 0.6641 [0.6585, 0.6697] | 0.6266 [0.6194, 0.6338] | 0.0197 [0.0181, 0.0212] | 0.6669 [0.6610, 0.6728] |
| 7 gated_student | 3 | 0.3504 [0.3442, 0.3565] | 0.6636 [0.6580, 0.6692] | 0.6266 [0.6194, 0.6338] | 0.0198 [0.0183, 0.0213] | 0.6682 [0.6623, 0.6741] |

Judged pool (Protocol A), the same systems:

| System | Seeds | ndcg@10 | ndcg_full | irrelevant@5 |
| --- | --- | --- | --- | --- |
| 0 random | 3 | 0.5777 [0.5740, 0.5814] | 0.7466 [0.7436, 0.7496] | 0.1614 [0.1566, 0.1664] |
| 1 bm25_tuned | 1 | 0.7055 [0.7011, 0.7098] | 0.8276 [0.8244, 0.8307] | 0.1166 [0.1121, 0.1212] |
| 2 bge_zero | 1 | 0.7362 [0.7322, 0.7404] | 0.8449 [0.8419, 0.8480] | 0.1008 [0.0966, 0.1050] |
| 3 bm25_minilm_tuned | 1 | 0.7202 [0.7161, 0.7242] | 0.8367 [0.8337, 0.8396] | 0.1107 [0.1065, 0.1151] |
| 4 fused | 3 | 0.7579 [0.7540, 0.7619] | 0.8583 [0.8554, 0.8612] | 0.0947 [0.0906, 0.0988] |
| 5 fused_teacher | 3 | 0.7868 [0.7831, 0.7906] | 0.8745 [0.8717, 0.8773] | 0.0879 [0.0841, 0.0919] |
| 6 fused_student | 3 | 0.7764 [0.7726, 0.7802] | 0.8686 [0.8658, 0.8714] | 0.0914 [0.0875, 0.0955] |
| 7 gated_student | 3 | 0.7720 [0.7682, 0.7759] | 0.8663 [0.8636, 0.8692] | 0.0924 [0.0884, 0.0964] |

### Pre-registered comparisons

| Comparison | a − b [95% CI], p | Criterion | Verdict |
| --- | --- | --- | --- |
| 7 vs 3 | +0.0437 [+0.0400, +0.0474], p = 0.0001 | interval above 0 | **Supported** |
| 4 vs 2 | +0.0677 [+0.0641, +0.0712], p = 0.0001 | interval above 0 | **Supported** |
| 6 vs 5 | -0.0084 [-0.0100, -0.0069], p = 0.0001 | lower bound above −0.005 | **Not met**: the whole interval is below −0.005 |
| 7 vs 6 | -0.0021 [-0.0029, -0.0014], p = 0.0001 | lower bound above −0.005, and less CPU | **Met**, but not deployed (D28) |

All four verdicts are the same as in the dev rehearsal.

- **The full system and the fine-tuned first stage both win.** Each beats its baseline by much more than the spread between seeds.
- **The student does not match the teacher.** The upper end of its interval is below −0.005, so the student is worse by more than the margin, not just unproven. Condensed nDCG@10 shows a smaller gap (-0.0025 [-0.0034, -0.0017]), so part of the gap comes from unlabelled products. On the judged pool the gap is -0.0104 [-0.0121, -0.0088], so the student does lose real ranking quality.
- **The gate passes its non-inferiority test.** Its interval excludes 0, so it costs a little quality, but less than the margin. In the load test it used 0.203 s of CPU per query against 0.234 s (both measured on the frozen artifact).

### What the deployed system adds over the baseline

System 6 against system 3 (exploratory):

| Measure | 6 − 3 [95% CI], p |
| --- | --- |
| nDCG@10, full corpus | +0.0458 [+0.0422, +0.0496], p = 0.0001 |
| nDCG@10 against system 3 at depth 100 | +0.0428 [+0.0392, +0.0466], p = 0.0001 |
| Condensed nDCG@10 | +0.1087 [+0.1046, +0.1131], p = 0.0001 |
| Irrelevant@5 | -0.0080 [-0.0095, -0.0064], p = 0.0001 |
| Judged pool nDCG@10 | +0.0562 [+0.0533, +0.0592], p = 0.0001 |

The deployed system beats system 3 on every measure here, including when system 3 reranks 100 products instead of 50. It also puts fewer irrelevant products in the top 5.

On latency, system 6 was within the 500 ms budget at 5 clients in both of its single-repeat runs, with little room, and system 3 misses it (628 ms).

This comparison is exploratory. The pre-registered one is 7 vs 3, because system 7 was the planned final system.

### Slices

Slice results are exploratory. P-values are adjusted with Benjamini-Hochberg, across all slices of the four primary comparisons together. `docs/evidence/phase-7.md` has every slice of every comparison.

- **7 vs 3.** The gain holds in every slice with an adjusted p below 0.05, except the small set of behavioural queries: +0.0147 [-0.0110, +0.0399], BH-adjusted p = 0.2793, n = 223. It grows with query length, from +0.0227 [+0.0127, +0.0324], BH-adjusted p = 0.0001, n = 1755 for one or two words to +0.0565 [+0.0503, +0.0627], BH-adjusted p = 0.0001, n = 2619 for five or more.
- **4 vs 2.** Fine-tuning and fusion help least for queries with rare words: +0.0461 [+0.0406, +0.0517], BH-adjusted p = 0.0001, n = 3034, against +0.0801 [+0.0739, +0.0863], BH-adjusted p = 0.0001, n = 3003 for common ones.
- **6 vs 5.** The student trails the teacher in most slices. The exceptions are small slices, such as negations (-0.0030 [-0.0073, +0.0012], BH-adjusted p = 0.1795, n = 689), where the interval is too wide to tell.
- **7 vs 6.** The gate's small loss is concentrated in short queries (-0.0053 [-0.0076, -0.0029], BH-adjusted p = 0.0001, n = 1755). No loss is detectable for queries that name a brand (+0.0001 [-0.0014, +0.0017], BH-adjusted p = 0.8780, n = 1039).

## 5. What each part bought (dev, three seeds)

These come from the ablations in `docs/ABLATIONS.md`. Arms were compared and chosen on dev, so they are slightly optimistic.

**Negatives for the bi-encoder.** Mining negatives with BM25 helped on the judged pool (+0.0178 [+0.0142, +0.0214], p = 0.0001) but not in full-corpus search (+0.0003 [-0.0042, +0.0047], p = 0.9083). Mining them again with the fine-tuned model itself helped there (+0.0164 [+0.0135, +0.0193]). Treating Substitutes as weak positives hurt search (-0.0067 [-0.0092, -0.0041], p = 0.0001). Fusing the best bi-encoder with BM25 beat tuned BM25 alone (+0.0611 [+0.0534, +0.0687], Protocol B).

**Teacher text.** Adding bullet points to what the teacher reads helped (+0.0133 [+0.0093, +0.0174], p = 0.0001 on the judged pool). The students read title and brand only, because they run inside each request.

**Did the teacher help?** Three contrasts, all for 6-layer students:

- **Whole recipe vs labels only:** +0.0067 [+0.0053, +0.0082], p = 0.0001 on test, Protocol B. This compares the full distillation recipe with a student trained on labels alone, and it changes more than one thing: the distilled student also starts from the teacher's layers, trains for more steps and sees unlabelled first-stage candidates scored by the teacher.
- **Teacher's scores alone:** +0.0033 [+0.0024, +0.0042], p = 0.0001 on test. Both students start from the teacher's layers and train for the same steps on the same data, so only the scores differ.
- **Starting point alone:** +0.0069 [+0.0037, +0.0100], p = 0.0001 on dev, Protocol A.

On test, both distillation contrasts are positive, and their intervals exclude 0.

- **The teacher's scores alone help, by a small amount.** On dev, the judged-pool version of the same-start contrast could not be told apart from 0. On test it is +0.0044 [+0.0034, +0.0054].
- **The rest of the recipe's gain is not separated.** The starting layers, the longer training and the unlabelled candidates all changed together.
- **The student still trails the teacher,** by more than the margin (section 4).

**Student size.** Three layers lost clearly against six (+0.0230 [+0.0173, +0.0289], p = 0.0001, dev, Protocol B), so size was not traded for speed.

## 6. Two surprises that changed the design

**Reranking hurt full-corpus search until it was mixed with the first-stage order.** The first distilled students were much better than no reranking on the judged pool, and below it in Protocol B. With the teacher alone deciding the order, Protocol B nDCG@10 peaked at depth 10 to 25 and fell as reranking went deeper. Meanwhile condensed nDCG rose, Irrelevant@5 fell and the unlabelled share rose (`docs/figures/depth.svg`).

Two explanations fit, and our data cannot separate them:

1. The reranker surfaces relevant products nobody labelled, which score 0.
2. The reranker, trained on judged pools only, promotes products unlike any it saw in training.

We now mix the reranked order with the first-stage order by reciprocal rank fusion, with one weight tuned on dev. The baseline got the same option and its own tuned weight (D23, D24). This was decided after seeing dev results, and it is disclosed as such. Labels for the unjudged products in the top 10 would settle which explanation is right.

**The served first stage lost more than our own margin.** On dev (seed 0, fused, Protocol B nDCG@10), exact search with PyTorch embeddings scored 0.3458. The served first stage scored 0.3396: an 8-bit HNSW index searched at ef 800, with an INT8 query encoder. With exact search, the INT8 encoder alone scored 0.3436, so most of the loss came from the index. A denser graph over 16-bit vectors, a wider search and an fp32 query encoder scored 0.3445. The cost is the encoder: 30 ms per query instead of 9 ms (D27). Systems 2 and 3 got the same settings.

## 7. The gate: a negative result

The gate is a logistic regression over 13 signals that exist before reranking. Among them: score margins, entropy of the top scores, overlap of the BM25 and dense lists, and query length. It was trained on the policy split to predict whether reranking would raise a query's nDCG@10 by more than 0.01.

- **AUC:** 0.60 on policy (cross-validated), 0.60 on dev. Gradient boosting was no better.
- **Threshold:** chosen on policy as the lowest rerank rate whose loss stays within half the margin. That rate is 70%.

On dev we compared the gate with four alternatives at equal rerank rate or equal measured CPU cost: never rerank, always rerank, random routing, and a fixed shallower depth (`docs/figures/gate_tradeoff.svg`).

- **Against random routing:** no detectable gain at any rate, with intervals wide enough to allow a small one (`results/gate_tradeoff_dev.csv`).
- **Against a shallower depth at the same CPU cost:** the gate scored lower at every rate, mostly within the interval.
- **Under load:** at 10 requests per second, p95 is 43 ms when nothing is reranked and 325 ms when everything is (`docs/figures/gate_sweep.svg`). Reranking a quarter of the queries already brings it to 269 ms, because the slowest requests are reranked ones. Reranking 5 products for every query costs about as much CPU (0.085 s per query, against 0.092 s), and has a p95 of 113 ms.

The planned rule for this outcome was to ship system 6, and we did (D28). On test, system 7 is still compared, because those comparisons were planned in advance.

On test, the gate cost -0.0021 [-0.0029, -0.0014] against always reranking. That is within the margin. In the load test it used 0.203 s of CPU per query against 0.234 s (both measured on the frozen artifact), so it meets the pre-registered criterion.

This does not change D28. The criterion compares the gate with reranking every query. The stronger alternative, a fixed shallower depth at the same cost, was compared on dev only, and it did at least as well. It was not pre-registered for test.

## 8. Serving

Load test of the container image on 4 cores and 8 GB of an AMD EPYC node. The clients ran on a second node, with closed loops of 1 to 25 clients, then fixed arrival rates. A rate is sustainable if the median p95 over three 30-second repeats stays within 500 ms with nothing refused.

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

After the freeze, on the frozen artifacts:

| System | Clients | Mean ms | p50 | p95 | p99 | QPS | CPU s/query | RSS GB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fused_ce.t1 | 1 | 238 | 235 | 315 | 344 | 4.2 | 0.228 | 3.81 |
| fused_ce.t1 | 5 | 297 | 280 | 479 | 544 | 16.7 | 0.234 | 4.20 |
| fused_ce.t1 | 10 | 605 | 570 | 1023 | 1171 | 16.3 | 0.238 | 4.50 |
| fused_ce.t1 | 25 | 1556 | 1551 | 2532 | 2996 | 15.6 | 0.242 | 5.37 |
| fused_ce.t1 | sustainable |  |  |  |  | 13.4 | US$0.0081 per 1k (projected) |  |
| gated.t1 | 1 | 196 | 227 | 322 | 337 | 5.1 | 0.190 | 3.81 |
| gated.t1 | 5 | 257 | 275 | 485 | 610 | 19.3 | 0.203 | 4.16 |
| gated.t1 | 10 | 526 | 398 | 1376 | 1651 | 18.8 | 0.208 | 4.48 |
| gated.t1 | 25 | 1352 | 879 | 3860 | 4498 | 18.2 | 0.209 | 5.29 |
| gated.t1 | sustainable |  |  |  |  | 15.5 | US$0.007 per 1k (projected) |  |

- **Deployed system (6):** p95 of 479 ms at 5 clients, within the budget but with little margin (the run before the freeze measured 456 ms), at 0.23 CPU seconds per query.
- **Baseline with a reranker (3):** 628 ms, which misses the budget. It reranks 50 products with a 12-layer model.
- **Gate (7):** saves CPU per query (0.20 s on the frozen artifact; 0.18 s in the run before the freeze; both single repeats), but not tail latency (485 ms p95 at 5 clients).

The dollar figures are projections from the public price of a c7i.2xlarge. Latency was measured on cluster nodes, not on that instance, because there were no AWS credentials.

A CI regression gate re-ranks a fixed set of 1,000 dev queries on a small catalogue. It blocks a change that lowers nDCG@10, search nDCG@10 or either retriever's own Recall@100 by more than 0.005, raises Irrelevant@5, or raises p95 by more than 15%. The base branch's code judges the change.

Three demonstration branches show it working: a harmless refactor passes, and two broken changes are blocked. One drops the segment ids; the other leaves BM25 three characters of the query. The second case once passed an earlier version of the gate, because fusion hid it. Checking each retriever alone fixed that (D19).

## 9. Errors

We followed 30 random dev failures through each stage (`docs/ERROR_ANALYSIS.md`):

- **14 are not clearly failures.** The products shown look relevant but carry no label.
- **10 are retrieval failures:** misspellings, model numbers, titles and author names that neither BM25 nor the bi-encoder match.
- **3 were caused by fusion** pushing down a product BM25 had ranked high.
- **2 by the reranker** moving an Exact product out of the top 10.
- **1 by a size attribute** that no stage read.

The causes were assigned by Claude from product titles, not by a person.

## 10. Limitations

- **Offline only.** There are no clicks, no users and no online test. Whether shoppers prefer system 6 is not shown.
- **Incomplete labels.** The judged products were chosen by Amazon's own search. Protocol B favours systems that stay close to it, and condensed nDCG only partly corrects for this.
- **Scope.** US English only, one catalogue snapshot, one CPU type, three seeds per trained system.
- **Choices made on dev.** Many settings and arms were compared on dev. Two design changes came after seeing dev results.
- **Near-repeated queries.** 5 test queries repeat a train query once punctuation and case are ignored, and 15 do once word order is ignored.
- **Not run.** No public deployment, and the pull-request regression gate has not run on GitHub. Both are written, and both are marked not verified.

## 11. Related work

A public model card ([albertobarnabo/ecommerce-product-search-reranker](https://huggingface.co/albertobarnabo/ecommerce-product-search-reranker)) also fine-tunes a bi-encoder and a reranker on ESCI. It found that an off-the-shelf MS MARCO reranker ranked judged pools worse than a fine-tuned bi-encoder. It reports about 0.57 nDCG@10 for a random order of the judged pool. Our random baseline on dev, 0.5779 [0.5703, 0.5856], agrees, which served as a check of the harness. This project differs in four ways:

- the controlled distillation ablation with a labels-only control;
- the routing gate compared with random routing and shallower depth;
- the load-tested CPU serving;
- the pre-registered single test run with paired statistics.
