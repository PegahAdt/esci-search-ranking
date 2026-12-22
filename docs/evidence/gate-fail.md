# Regression gate: two broken changes are blocked

Same procedure, jobs 12322173 and 12322174. Both jobs exit with code 1, which blocks the merge.

## `demo/broken-segment-ids`: DELIBERATELY BROKEN: segment ids dropped, to prove that the gate blocks it

#### Regression gate: FAILED

Judged pool (Protocol A) unless stated, fixed dev subset, INT8 model.

| Check | Reference | This change | Rule | Result |
| --- | --- | --- | --- | --- |
| nDCG@10 vs committed baseline | 0.7701 | 0.7387 | drop <= 0.005 | **fail** |
| nDCG@10 vs base branch | 0.7701 | 0.7387 | drop <= 0.005 | **fail** |
| Search nDCG@10, small catalogue vs committed baseline | 0.6429 | 0.5947 | drop <= 0.005 | **fail** |
| Search nDCG@10, small catalogue vs base branch | 0.6429 | 0.5947 | drop <= 0.005 | **fail** |
| bm25 alone, Recall@100 vs committed baseline | 0.7985 | 0.7985 | drop <= 0.005 | pass |
| bm25 alone, Recall@100 vs base branch | 0.7985 | 0.7985 | drop <= 0.005 | pass |
| dense alone, Recall@100 vs committed baseline | 0.9111 | 0.9111 | drop <= 0.005 | pass |
| dense alone, Recall@100 vs base branch | 0.9111 | 0.9111 | drop <= 0.005 | pass |
| Irrelevant@5 vs base branch | 0.0950 | 0.1020 | no rise | **fail** |
| p95 latency, ms, vs base branch | 309.0028 | 311.3167 | rise <= 15% | pass |

## `demo/broken-retrieval`: DELIBERATELY BROKEN: BM25 sees three characters of the query, to prove that the gate blocks it

#### Regression gate: FAILED

Judged pool (Protocol A) unless stated, fixed dev subset, INT8 model.

| Check | Reference | This change | Rule | Result |
| --- | --- | --- | --- | --- |
| nDCG@10 vs committed baseline | 0.7701 | 0.7701 | drop <= 0.005 | pass |
| nDCG@10 vs base branch | 0.7701 | 0.7701 | drop <= 0.005 | pass |
| Search nDCG@10, small catalogue vs committed baseline | 0.6429 | 0.6445 | drop <= 0.005 | pass |
| Search nDCG@10, small catalogue vs base branch | 0.6429 | 0.6445 | drop <= 0.005 | pass |
| bm25 alone, Recall@100 vs committed baseline | 0.7985 | 0.0750 | drop <= 0.005 | **fail** |
| bm25 alone, Recall@100 vs base branch | 0.7985 | 0.0750 | drop <= 0.005 | **fail** |
| dense alone, Recall@100 vs committed baseline | 0.9111 | 0.9111 | drop <= 0.005 | pass |
| dense alone, Recall@100 vs base branch | 0.9111 | 0.9111 | drop <= 0.005 | pass |
| Irrelevant@5 vs base branch | 0.0950 | 0.0950 | no rise | pass |
| p95 latency, ms, vs base branch | 275.2603 | 273.0420 | rise <= 15% | pass |
