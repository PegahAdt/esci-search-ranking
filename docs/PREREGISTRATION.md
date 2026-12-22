# Pre-registration of the test run

Written before the test split was opened. The commit that carries the tag `freeze` holds the code, configurations and this text. Results are added elsewhere, never here.

## What is run
`python -m esci_search.load_data --export-test` writes the test files, then `scripts/final_systems.sh engines|teacher|record test "<reason>"` runs, once. The same script was run on dev first. A check (`esci_search.preflight`) refuses to start unless every artifact exists, the settings agree, this file exists, the code that runs is the commit tagged `freeze`, and every model and served file still has the checksum listed in `configs/frozen.json`.

| # | System | Seeds | Artifact |
|---|---|---|---|
| 0 | Random order | 3 | none |
| 1 | BM25, default and tuned | 1 | index |
| 2 | BGE bi-encoder, zero-shot | 1 | served, HNSW-fp16 |
| 3 | Tuned BM25 + MiniLM cross-encoder, depth 50, own tuned first-stage weight (depth 100 also run) | 1 | served |
| 4 | Tuned BM25 + fine-tuned bi-encoder (`bi_self`), fused | 3 | served |
| 5 | 4 + teacher (`teacher_bullets`), depth 25 | 3 | system 4 served, teacher in PyTorch |
| 6 | 4 + student (`st6_cand`), depth 25 | 3 | served |
| 7 | 6 + gate | 3 | served |
| 6c | 4 + labels-only student, depth 25 (control) | 3 | PyTorch, compared with 6 in PyTorch |
| 6c, 6t | 4 + `st6_labels_tinit` and 4 + `st6_both` (same start and steps, without and with the teacher's scores) | 3 | PyTorch |

Seed s means the whole trained chain (D21). Seed 0 is the deployed artifact.

**System 6 is the deployed system, not 7.** On dev (seed 0) the gate had no detectable gain over random routing, and scored below a fixed shallower depth of the same CPU cost (D28). System 7 is still run, because its comparisons below were planned before that result was known.

## Primary comparisons
Metric: nDCG@10, Protocol B (full corpus, unlabelled products count as 0), official gains, seed-averaged per query. 95% paired bootstrap interval over queries (10,000 resamples), paired permutation test (10,000).

| Comparison | Claim to test | Supported if |
|---|---|---|
| 7 vs 3 | The full system beats the strong cheap baseline | interval above 0 |
| 4 vs 2 | Fine-tuning and fusion beat the off-the-shelf bi-encoder | interval above 0 |
| 6 vs 5 | The student is about as good as its teacher | lower bound above -0.005 |
| 7 vs 6 | The gate costs no quality, and saves CPU time | lower bound above -0.005, and lower CPU seconds per query in the load test |

For 7 vs 3 and 4 vs 2, a difference that is smaller than the seed spread is reported as no effect, whatever its p-value. For 6 vs 5 and 7 vs 6 only the lower bound decides. The four tests answer four separate questions and are not corrected for each other. Slice tests are corrected with Benjamini-Hochberg over all slice tests of the split.

## Exploratory
Everything else, including Protocol A, condensed nDCG, Irrelevant@5, all slices, 4 vs 1, 3 vs 1, 6 vs 4, and:

- **6 vs 3**, also with system 3 at depth 100: the deployed system against the strong cheap baseline.
- **Did the teacher help?** 6 vs 6c compares whole recipes. They differ in more than the teacher's scores: the control starts from the public checkpoint and trains for fewer steps. `st6_both` vs `st6_labels_tinit` differs in the scores alone.

## What we already expect from dev
- 7 vs 6 may hold on quality and still not justify the gate: a fixed shallower depth saves the same CPU time and scored higher on dev at every rate we tried, mostly within the interval.
- 6 vs 5 may well fail: on dev the student is behind its teacher.
- Protocol B favours systems that stay close to the products Amazon's search showed, because those carry the labels. Condensed nDCG and the unjudged rate are printed beside it, and the report says which conclusions depend on this.
- Settings were chosen on dev, so test values may be slightly lower for our systems. System 3 was tuned on the same grid.

## If something breaks
A crash is resumed without looking at results. If a genuine bug is found afterwards, it is fixed, the run is repeated, and both runs are reported.
