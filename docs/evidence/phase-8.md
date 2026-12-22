# Phase 8 evidence

Commit 0507f3c, 2026-12-22.

## `python scripts/render_docs.py --check && echo documents match the store`

```
documents match the store
```

## `python3 -c "import re; t=open('docs/REPORT.md').read(); t=re.sub(r'^\|.*\|$', '', t, flags=re.M); print(len(t.split()), 'words in docs/REPORT.md, tables excluded')"`

2582 words in docs/REPORT.md, tables excluded

## `python scripts/facts.py repro  # table`

| Topic | Name | Value | Unit | Context |
| --- | --- | --- | --- | --- |
| repro | committed | 0.2849 | ndcg | SLURM job 12331211, fresh clone, clean container, system 1 dev Protocol B nDCG@10 |
| repro | reproduced | 0.2849 | ndcg | SLURM job 12331211, fresh clone, clean container, system 1 dev Protocol B nDCG@10 |
| repro | seconds | 718 | s | SLURM job 12331211, fresh clone, clean container, system 1 dev Protocol B nDCG@10 |

## `python scripts/facts.py failures/dev  # table`

| Topic | Name | Value | Unit | Context |
| --- | --- | --- | --- | --- |
| failures/dev | attribute | 1 | queries | hand-labelled by Claude |
| failures/dev | fusion | 3 | queries | hand-labelled by Claude |
| failures/dev | label gap | 14 | queries | hand-labelled by Claude |
| failures/dev | reranker | 2 | queries | hand-labelled by Claude |
| failures/dev | retrieval, all | 10 | queries |  |
| failures/dev | retrieval, misspellings | 4 | queries | hand-labelled by Claude |
| failures/dev | retrieval, names | 6 | queries | hand-labelled by Claude |
| failures/dev | total | 30 | queries | random dev failures, lowest fifth |

## `python scripts/facts.py usage  # table`

| Topic | Name | Value | Unit | Context |
| --- | --- | --- | --- | --- |
| usage | aws_usd | 0 | USD | no AWS credentials on this machine; nothing was created; cap 50 |
| usage | gpu_hours | 9.043 | hours | 79 GPU jobs, whole GPU x wall time, cap 40 |
| usage | scratch_gb | 90.94 | GB | data, models, indices and runs on scratch |

## `ls README.md HANDOFF.md docs/REPORT.md docs/RESUME.md docs/ERROR_ANALYSIS.md results/index.html docs/figures/systems.svg`

```
HANDOFF.md
README.md
docs/ERROR_ANALYSIS.md
docs/REPORT.md
docs/RESUME.md
docs/figures/systems.svg
results/index.html
```
