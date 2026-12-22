# ranking-eval

Offline evaluation for ranking systems that makes the usual mistakes hard to make. It takes a file of scores and a file of labels, and gives metrics with intervals, paired comparisons and tables. It knows nothing about the models that produced the scores.

What it refuses to do:

- store a metric without a confidence interval;
- read the test split without `--final` and a written reason, and every such access is logged;
- compare systems on different queries or different labels (runs stored before labels were hashed give a warning), or keep a comparison after one of its runs was replaced;
- rank a judged pool with products missing or added.

## Install

```bash
pip install ./packages/ranking-eval
```

It needs Python 3.11 or newer, numpy, pandas and pyarrow.

## Quickstart

```python
import pandas as pd
from ranking_eval import compare, per_query_metrics

labels = pd.DataFrame(
    [("q1", "a", "E"), ("q1", "b", "S"), ("q1", "c", "I"), ("q2", "d", "E"), ("q2", "e", "I")],
    columns=["query_id", "product_id", "label"],
)
good = labels.assign(score=[3.0, 2.0, 1.0, 2.0, 1.0])
poor = labels.assign(score=[1.0, 2.0, 3.0, 2.0, 1.0])

queries = ["q1", "q2"]
a = per_query_metrics(good, labels, queries, protocol="A")["ndcg@10"]
b = per_query_metrics(poor, labels, queries, protocol="A")["ndcg@10"]
result = compare(a, b)
print(f"{result.delta:+.3f} [{result.lo:+.3f}, {result.hi:+.3f}]")
print("not worse by more than 0.005:", result.non_inferior(margin=0.005))
```

## Command line

The command line keeps everything in one SQLite file, by default `results/results.sqlite`.

```bash
ranking-eval load-queries queries.parquet
ranking-eval evaluate bm25.parquet --qrels qrels.parquet --protocol B --system bm25 --variant tuned --artifact "bm25s 0.2"
ranking-eval evaluate dense.parquet --qrels qrels.parquet --protocol B --system dense --variant v1 --artifact "exact search"
ranking-eval compare dense/v1 bm25/tuned --name "dense vs BM25" --protocol B --slices
ranking-eval report
```

| File | Columns |
| --- | --- |
| queries | `query_id`, and any number of `slice_*` columns |
| qrels | `query_id`, `product_id`, `label` (`E`, `S`, `C` or `I`) |
| run | `query_id`, `product_id`, `score` |

Use `--seed` for each training seed of the same system. Comparisons average the seeds per query first, and show the spread between seeds beside the difference.

## The two protocols

- **A, judged pool.** The system orders exactly the products that were labelled for a query. Even a random order scores high, so always show a random baseline beside it.
- **B, full corpus.** The system searches everything, and the first 200 products count. Unlabelled products have gain 0. Labelling more of them could move `ndcg@10` up or down, because the ideal ranking changes too. Read it with `unjudged@10` (how much was unlabelled) and `ndcg@10_condensed` (unlabelled products removed).

Never put numbers from A and B in one ranking of systems.

## Conventions

- Gains are E = 1, S = 0.1, C = 0.01, I = 0, linear, with a 1 / log2(rank + 1) discount. `ndcg@10_sens` uses S = 0.3 and C = 0.1.
- The ideal ranking uses every labelled product, retrieved or not. A query with nothing relevant scores 0.
- Ties are broken by product id, and a repeated product counts once.
- Recall is undefined for a query with no Exact product, and is left out of the mean.
- Intervals are 95% percentile bootstraps over queries (10,000 resamples). P-values come from a paired sign-flip permutation test. The slice tests of a split are corrected together with Benjamini-Hochberg.

The intervals describe uncertainty about queries. They do not cover label errors, or the difference between offline labels and what shoppers do.

## Limits

The labels and gains are those of ESCI. For another label set, change the mappings in `metrics.py`. The test lock prevents accidents, not intent: anyone with the files can read them.
