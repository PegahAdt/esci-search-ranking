# Error analysis: 30 failures on dev

**System:** the deployed system 6, served artifact `v2_s0`, Protocol B.

**What counts as a failure:** a dev query whose nDCG@10 is in the lowest fifth of all dev queries. Every dev query has at least one Exact product. Thirty of these queries were drawn at random (seed 0).

**How each one was labelled:** for every query, `python -m esci_search.failures` follows the best Exact product through each stage, from the BM25 list to the dense list, the fused list and the final order, and prints the top three products shown. The table is in `results/failures_dev.csv`.

The primary cause of each failure was assigned by reading these titles (`results/failure_causes_dev.csv`). This is a judgement by Claude, not by a person, and a second reader may group some cases differently.

**Why dev and not test:** labelling failures means reading queries and products closely. Doing that on test would turn it into a split we have looked at.

{{file results/failure_table_dev.md}}

## What this says

- **Almost half are not clearly failures.** The products shown look relevant but were never labelled. ESCI labels only products that Amazon's own search showed for the query, so most likely these were not shown. Protocol B scores them 0. This is the gap that condensed nDCG and the unjudged rate try to measure (D22), and only new labels can close it.
- **Retrieval is the main real cause.** Misspellings, model numbers, titles and author names fail in both retrievers: the lexical one needs the exact token, and the dense one does not know rare identifiers. Spelling correction is out of scope for this project. Identifier matching would need fields such as author or model, which the catalogue does not hold apart.
- **Fusion and reranking cause few of these failures.** In three cases, fusion pushed a product down that BM25 had ranked high, twice because the query held an identifier or a colour name. A cheap fix to test would be a higher BM25 weight when the query contains a token that looks like an identifier. The reranker moved an Exact product out of the top 10 twice.
- **Attributes such as size and age** are read by neither stage reliably. This came up once here, and more often in the products shown above the Exact one.
