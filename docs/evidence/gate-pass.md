# Regression gate: a harmless change passes

`scripts/local_gate.sh` with base = the frozen code plus documents, head = branch `demo/harmless` (a refactor of `engine.py`). Run on a compute node, job 12322172. GitHub Actions could not be used (D03).

### Regression gate: passed

Judged pool (Protocol A) unless stated, fixed dev subset, INT8 model.

| Check | Reference | This change | Rule | Result |
| --- | --- | --- | --- | --- |
| nDCG@10 vs committed baseline | 0.7701 | 0.7701 | drop <= 0.005 | pass |
| nDCG@10 vs base branch | 0.7701 | 0.7701 | drop <= 0.005 | pass |
| Search nDCG@10, small catalogue vs committed baseline | 0.6429 | 0.6429 | drop <= 0.005 | pass |
| Search nDCG@10, small catalogue vs base branch | 0.6429 | 0.6429 | drop <= 0.005 | pass |
| bm25 alone, Recall@100 vs committed baseline | 0.7985 | 0.7985 | drop <= 0.005 | pass |
| bm25 alone, Recall@100 vs base branch | 0.7985 | 0.7985 | drop <= 0.005 | pass |
| dense alone, Recall@100 vs committed baseline | 0.9111 | 0.9111 | drop <= 0.005 | pass |
| dense alone, Recall@100 vs base branch | 0.9111 | 0.9111 | drop <= 0.005 | pass |
| Irrelevant@5 vs base branch | 0.0950 | 0.0950 | no rise | pass |
| p95 latency, ms, vs base branch | 306.8817 | 282.1287 | rise <= 15% | pass |
