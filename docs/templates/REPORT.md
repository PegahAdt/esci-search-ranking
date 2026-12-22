# Product search on ESCI: what retrieval, distillation and routing buy, measured

## 1. The question

Can a small team build product search that is clearly better than strong cheap baselines, serve it on CPU within a latency budget, and know how sure it is of each claim? This project answers that on the Amazon Shopping Queries Dataset (ESCI), US English: {{fact data/queries|train|,.0f}} training queries, {{fact data/queries|test|,.0f}} test queries and {{fact data/catalogue|us products|,.0f}} products.

The system has four parts:

1. **Retrieve:** tuned BM25 and a fine-tuned bi-encoder, fused with reciprocal rank fusion.
2. **Rerank:** the top of the list, with a cross-encoder distilled from a larger teacher.
3. **Route:** a gate that decides per query whether reranking is worth its cost.
4. **Serve:** on 4 CPU cores, with a 500 ms p95 budget at 5 concurrent clients.

The measurement is the main deliverable. A negative result, measured properly, counts.

## 2. How we measured

**Labels.** ESCI labels each judged product of a query as Exact, Substitute, Complement or Irrelevant. We use gains of 1, 0.1, 0.01 and 0, and nDCG@10 as the primary metric.

**Two protocols, never mixed.**

- **Protocol A** ranks only the products labelled for a query, a median of {{fact data/judged_per_query|dev p50|.0f}} per dev query. Even a random order scores {{ci 0/random|test|A|ndcg@10}} on test, so it measures ordering among plausible products, not search.
- **Protocol B** searches the whole catalogue and scores the top 200. Products nobody labelled count as 0. Labelling more of them could move nDCG@10 up or down, because the ideal ranking changes too. The metric rewards systems that return the products Amazon's search returned when the labels were made. Each Protocol B number therefore has two companions: the unlabelled share of the top 10, and nDCG@10 computed on labelled products only ("condensed").

The primary comparisons use Protocol B, because search is what is served (D04).

**Statistics.**

- Every value has a 95% bootstrap interval over queries.
- Comparisons are paired by query. They report the difference with its interval and a sign-flip permutation p-value.
- Systems trained with three seeds are averaged per query first. The seed-to-seed range is printed beside each difference: a difference inside it is reported as no effect.
- "As good as" means non-inferior with a margin of 0.005 nDCG@10: the lower end of the interval is above −0.005.
- Slice tests are corrected together with Benjamini-Hochberg.

**Splits.** Splits are by query: train, dev for every choice, policy for fitting the gate and the calibration, and the official test split. The harness refuses test without a flag and a written reason, and logs every access. Test was evaluated once, by `scripts/final_systems.sh`, after the plan was committed in `docs/PREREGISTRATION.md` and tagged `freeze`. The same script had run on dev first. A checksum list makes sure the models are the ones frozen. After the run, test was read once more, to count test queries that nearly repeat a train query ({{fact data/near_duplicates|train-test, word order ignored|.0f}} when word order is ignored). This was not pre-registered and changed nothing (D30).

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

{{table test|B|ndcg@10,ndcg@10_condensed,recall@100,irrelevant@5,unjudged@10|0/bm25_top50_shuffled,1/bm25_tuned,2/bge_zero,3/bm25_minilm_tuned,4/fused,5/fused_teacher,6/fused_student,7/gated_student}}

Judged pool (Protocol A), the same systems:

{{table test|A|ndcg@10,ndcg_full,irrelevant@5|0/random,1/bm25_tuned,2/bge_zero,3/bm25_minilm_tuned,4/fused,5/fused_teacher,6/fused_student,7/gated_student}}

### Pre-registered comparisons

| Comparison | a − b [95% CI], p | Criterion | Verdict |
| --- | --- | --- | --- |
| 7 vs 3 | {{cmp 7 vs 3|test|B|ndcg@10}} | interval above 0 | **Supported** |
| 4 vs 2 | {{cmp 4 vs 2|test|B|ndcg@10}} | interval above 0 | **Supported** |
| 6 vs 5 | {{cmp 6 vs 5|test|B|ndcg@10}} | lower bound above −0.005 | **Not met**: the whole interval is below −0.005 |
| 7 vs 6 | {{cmp 7 vs 6|test|B|ndcg@10}} | lower bound above −0.005, and less CPU | **Met**, but not deployed (D28) |

All four verdicts are the same as in the dev rehearsal.

- **The full system and the fine-tuned first stage both win.** Each beats its baseline by much more than the spread between seeds.
- **The student does not match the teacher.** The upper end of its interval is below −0.005, so the student is worse by more than the margin, not just unproven. Condensed nDCG@10 shows a smaller gap ({{cmpshort 6 vs 5|test|B|ndcg@10_condensed}}), so part of the gap comes from unlabelled products. On the judged pool the gap is {{cmpshort 6 vs 5|test|A|ndcg@10}}, so the student does lose real ranking quality.
- **The gate passes its non-inferiority test.** Its interval excludes 0, so it costs a little quality, but less than the margin. In the load test it used {{fact load/deployed.gated.t1|closed 5 cpu_s_per_query|.3f}} s of CPU per query against {{fact load/deployed.fused_ce.t1|closed 5 cpu_s_per_query|.3f}} s (both measured on the frozen artifact).

### What the deployed system adds over the baseline

System 6 against system 3 (exploratory):

| Measure | 6 − 3 [95% CI], p |
| --- | --- |
| nDCG@10, full corpus | {{cmp 6 vs 3|test|B|ndcg@10}} |
| nDCG@10 against system 3 at depth 100 | {{cmp 6 vs 3 at depth 100|test|B|ndcg@10}} |
| Condensed nDCG@10 | {{cmp 6 vs 3|test|B|ndcg@10_condensed}} |
| Irrelevant@5 | {{cmp 6 vs 3|test|B|irrelevant@5}} |
| Judged pool nDCG@10 | {{cmp 6 vs 3|test|A|ndcg@10}} |

The deployed system beats system 3 on every measure here, including when system 3 reranks 100 products instead of 50. It also puts fewer irrelevant products in the top 5.

On latency, system 6 was within the 500 ms budget at 5 clients in both of its single-repeat runs, with little room, and system 3 misses it ({{fact load/final.bm25_ce.t1|closed 5 latency p95|.0f}} ms).

This comparison is exploratory. The pre-registered one is 7 vs 3, because system 7 was the planned final system.

### Slices

Slice results are exploratory. P-values are adjusted with Benjamini-Hochberg, across all slices of the four primary comparisons together. `docs/evidence/phase-7.md` has every slice of every comparison.

- **7 vs 3.** The gain holds in every slice with an adjusted p below 0.05, except the small set of behavioural queries: {{cmpslice 7 vs 3|test|B|ndcg@10|source=behavioral}}. It grows with query length, from {{cmpslice 7 vs 3|test|B|ndcg@10|length=1-2}} for one or two words to {{cmpslice 7 vs 3|test|B|ndcg@10|length=5+}} for five or more.
- **4 vs 2.** Fine-tuning and fusion help least for queries with rare words: {{cmpslice 4 vs 2|test|B|ndcg@10|rarity=rare}}, against {{cmpslice 4 vs 2|test|B|ndcg@10|rarity=common}} for common ones.
- **6 vs 5.** The student trails the teacher in most slices. The exceptions are small slices, such as negations ({{cmpslice 6 vs 5|test|B|ndcg@10|source=negations}}), where the interval is too wide to tell.
- **7 vs 6.** The gate's small loss is concentrated in short queries ({{cmpslice 7 vs 6|test|B|ndcg@10|length=1-2}}). No loss is detectable for queries that name a brand ({{cmpslice 7 vs 6|test|B|ndcg@10|brand=brand}}).

## 5. What each part bought (dev, three seeds)

These come from the ablations in `docs/ABLATIONS.md`. Arms were compared and chosen on dev, so they are slightly optimistic.

**Negatives for the bi-encoder.** Mining negatives with BM25 helped on the judged pool ({{cmp bm25 vs in-batch negatives|dev|A|ndcg@10}}) but not in full-corpus search ({{cmp bm25 vs in-batch negatives|dev|B|ndcg@10}}). Mining them again with the fine-tuned model itself helped there ({{cmpshort self vs bm25 negatives|dev|B|ndcg@10}}). Treating Substitutes as weak positives hurt search ({{cmp Substitute weak positive vs excluded|dev|B|ndcg@10}}). Fusing the best bi-encoder with BM25 beat tuned BM25 alone ({{cmpshort fused self vs tuned BM25|dev|B|ndcg@10}}, Protocol B).

**Teacher text.** Adding bullet points to what the teacher reads helped ({{cmp text: + bullets vs title + brand|dev|A|ndcg@10}} on the judged pool). The students read title and brand only, because they run inside each request.

**Did the teacher help?** Three contrasts, all for 6-layer students:

- **Whole recipe vs labels only:** {{cmp distillation recipe vs labels only|test|B|ndcg@10}} on test, Protocol B. This compares the full distillation recipe with a student trained on labels alone, and it changes more than one thing: the distilled student also starts from the teacher's layers, trains for more steps and sees unlabelled first-stage candidates scored by the teacher.
- **Teacher's scores alone:** {{cmp teacher scores vs labels, same start|test|B|ndcg@10}} on test. Both students start from the teacher's layers and train for the same steps on the same data, so only the scores differ.
- **Starting point alone:** {{cmp start from teacher vs public checkpoint|dev|A|ndcg@10}} on dev, Protocol A.

On test, both distillation contrasts are positive, and their intervals exclude 0.

- **The teacher's scores alone help, by a small amount.** On dev, the judged-pool version of the same-start contrast could not be told apart from 0. On test it is {{cmpshort teacher scores vs labels, same start|test|A|ndcg@10}}.
- **The rest of the recipe's gain is not separated.** The starting layers, the longer training and the unlabelled candidates all changed together.
- **The student still trails the teacher,** by more than the margin (section 4).

**Student size.** Three layers lost clearly against six ({{cmp 6 vs 3 layers|dev|B|ndcg@10}}, dev, Protocol B), so size was not traded for speed.

## 6. Two surprises that changed the design

**Reranking hurt full-corpus search until it was mixed with the first-stage order.** The first distilled students were much better than no reranking on the judged pool, and below it in Protocol B. With the teacher alone deciding the order, Protocol B nDCG@10 peaked at depth 10 to 25 and fell as reranking went deeper. Meanwhile condensed nDCG rose, Irrelevant@5 fell and the unlabelled share rose (`docs/figures/depth.svg`).

Two explanations fit, and our data cannot separate them:

1. The reranker surfaces relevant products nobody labelled, which score 0.
2. The reranker, trained on judged pools only, promotes products unlike any it saw in training.

We now mix the reranked order with the first-stage order by reciprocal rank fusion, with one weight tuned on dev. The baseline got the same option and its own tuned weight (D23, D24). This was decided after seeing dev results, and it is disclosed as such. Labels for the unjudged products in the top 10 would settle which explanation is right.

**The served first stage lost more than our own margin.** On dev (seed 0, fused, Protocol B nDCG@10), exact search with PyTorch embeddings scored {{fact serving_loss/bi_self_s0|PyTorch, exact, fused|.4f}}. The served first stage scored {{fact serving_loss/bi_self_s0|ONNX INT8, bi_self_s0 ef=800, fused|.4f}}: an 8-bit HNSW index searched at ef 800, with an INT8 query encoder. With exact search, the INT8 encoder alone scored {{fact serving_loss/bi_self_s0|ONNX INT8, exact, fused|.4f}}, so most of the loss came from the index. A denser graph over 16-bit vectors, a wider search and an fp32 query encoder scored {{fact serving_loss/bi_self_s0|ONNX fp32, bi_self_s0-fp16-m48-c400 ef=1600, fused|.4f}}. The cost is the encoder: {{fact serving_loss/bi_self_s0|model.fp32.onnx encode|.0f}} ms per query instead of {{fact serving_loss/bi_self_s0|model.int8.onnx encode|.0f}} ms (D27). Systems 2 and 3 got the same settings.

## 7. The gate: a negative result

The gate is a logistic regression over 13 signals that exist before reranking. Among them: score margins, entropy of the top scores, overlap of the BM25 and dense lists, and query length. It was trained on the policy split to predict whether reranking would raise a query's nDCG@10 by more than 0.01.

- **AUC:** {{fact gate|policy AUC logistic|.2f}} on policy (cross-validated), {{fact gate|dev AUC logistic|.2f}} on dev. Gradient boosting was no better.
- **Threshold:** chosen on policy as the lowest rerank rate whose loss stays within half the margin. That rate is {{fact gate|chosen policy rerank rate|.0%}}.

On dev we compared the gate with four alternatives at equal rerank rate or equal measured CPU cost: never rerank, always rerank, random routing, and a fixed shallower depth (`docs/figures/gate_tradeoff.svg`).

- **Against random routing:** no detectable gain at any rate, with intervals wide enough to allow a small one (`results/gate_tradeoff_dev.csv`).
- **Against a shallower depth at the same CPU cost:** the gate scored lower at every rate, mostly within the interval.
- **Under load:** at 10 requests per second, p95 is {{fact load/sweep.gated.t1.r0|open 10.0 latency p95|.0f}} ms when nothing is reranked and {{fact load/sweep.gated.t1.r1|open 10.0 latency p95|.0f}} ms when everything is (`docs/figures/gate_sweep.svg`). Reranking a quarter of the queries already brings it to {{fact load/sweep.gated.t1.r0.25|open 10.0 latency p95|.0f}} ms, because the slowest requests are reranked ones. Reranking 5 products for every query costs about as much CPU ({{fact load/sweep.fused_ce.t1.d5|open 10.0 cpu_s_per_query|.3f}} s per query, against {{fact load/sweep.gated.t1.r0.25|open 10.0 cpu_s_per_query|.3f}} s), and has a p95 of {{fact load/sweep.fused_ce.t1.d5|open 10.0 latency p95|.0f}} ms.

The planned rule for this outcome was to ship system 6, and we did (D28). On test, system 7 is still compared, because those comparisons were planned in advance.

On test, the gate cost {{cmpshort 7 vs 6|test|B|ndcg@10}} against always reranking. That is within the margin. In the load test it used {{fact load/deployed.gated.t1|closed 5 cpu_s_per_query|.3f}} s of CPU per query against {{fact load/deployed.fused_ce.t1|closed 5 cpu_s_per_query|.3f}} s (both measured on the frozen artifact), so it meets the pre-registered criterion.

This does not change D28. The criterion compares the gate with reranking every query. The stronger alternative, a fixed shallower depth at the same cost, was compared on dev only, and it did at least as well. It was not pre-registered for test.

## 8. Serving

Load test of the container image on 4 cores and 8 GB of an AMD EPYC node. The clients ran on a second node, with closed loops of 1 to 25 clients, then fixed arrival rates. A rate is sustainable if the median p95 over three 30-second repeats stays within 500 ms with nothing refused.

{{file results/latency_final.md}}

- **Deployed system (6):** p95 of {{fact load/deployed.fused_ce.t1|closed 5 latency p95|.0f}} ms at 5 clients, within the budget but with little margin (the run before the freeze measured {{fact load/final.fused_ce.t1|closed 5 latency p95|.0f}} ms), at {{fact load/deployed.fused_ce.t1|closed 5 cpu_s_per_query|.2f}} CPU seconds per query.
- **Baseline with a reranker (3):** {{fact load/final.bm25_ce.t1|closed 5 latency p95|.0f}} ms, which misses the budget. It reranks 50 products with a 12-layer model.
- **Gate (7):** saves CPU per query ({{fact load/deployed.gated.t1|closed 5 cpu_s_per_query|.2f}} s on the frozen artifact; {{fact load/final.gated.t1|closed 5 cpu_s_per_query|.2f}} s in the run before the freeze; both single repeats), but not tail latency ({{fact load/deployed.gated.t1|closed 5 latency p95|.0f}} ms p95 at 5 clients).

The dollar figures are projections from the public price of a c7i.2xlarge. Latency was measured on cluster nodes, not on that instance, because there were no AWS credentials.

A CI regression gate re-ranks a fixed set of 1,000 dev queries on a small catalogue. It blocks a change that lowers nDCG@10, search nDCG@10 or either retriever's own Recall@100 by more than 0.005, raises Irrelevant@5, or raises p95 by more than 15%. The base branch's code judges the change.

Three demonstration branches show it working: a harmless refactor passes, and two broken changes are blocked. One drops the segment ids; the other leaves BM25 three characters of the query. The second case once passed an earlier version of the gate, because fusion hid it. Checking each retriever alone fixed that (D19).

## 9. Errors

We followed {{fact failures/dev|total|.0f}} random dev failures through each stage (`docs/ERROR_ANALYSIS.md`):

- **{{fact failures/dev|label gap|.0f}} are not clearly failures.** The products shown look relevant but carry no label.
- **{{fact failures/dev|retrieval, all|.0f}} are retrieval failures:** misspellings, model numbers, titles and author names that neither BM25 nor the bi-encoder match.
- **{{fact failures/dev|fusion|.0f}} were caused by fusion** pushing down a product BM25 had ranked high.
- **{{fact failures/dev|reranker|.0f}} by the reranker** moving an Exact product out of the top 10.
- **{{fact failures/dev|attribute|.0f}} by a size attribute** that no stage read.

The causes were assigned by Claude from product titles, not by a person.

## 10. Limitations

- **Offline only.** There are no clicks, no users and no online test. Whether shoppers prefer system 6 is not shown.
- **Incomplete labels.** The judged products were chosen by Amazon's own search. Protocol B favours systems that stay close to it, and condensed nDCG only partly corrects for this.
- **Scope.** US English only, one catalogue snapshot, one CPU type, three seeds per trained system.
- **Choices made on dev.** Many settings and arms were compared on dev. Two design changes came after seeing dev results.
- **Near-repeated queries.** {{fact data/near_duplicates|train-test, punctuation and case ignored|.0f}} test queries repeat a train query once punctuation and case are ignored, and {{fact data/near_duplicates|train-test, word order ignored|.0f}} do once word order is ignored.
- **Not run.** No public deployment, and the pull-request regression gate has not run on GitHub. Both are written, and both are marked not verified.

## 11. Related work

A public model card ([albertobarnabo/ecommerce-product-search-reranker](https://huggingface.co/albertobarnabo/ecommerce-product-search-reranker)) also fine-tunes a bi-encoder and a reranker on ESCI. It found that an off-the-shelf MS MARCO reranker ranked judged pools worse than a fine-tuned bi-encoder. It reports about 0.57 nDCG@10 for a random order of the judged pool. Our random baseline on dev, {{ci 0/random|dev|A|ndcg@10}}, agrees, which served as a check of the harness. This project differs in four ways:

- the controlled distillation ablation with a labels-only control;
- the routing gate compared with random routing and shallower depth;
- the load-tested CPU serving;
- the pre-registered single test run with paired statistics.
