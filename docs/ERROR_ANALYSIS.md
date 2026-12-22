<!-- Generated from docs/templates/ERROR_ANALYSIS.md by scripts/render_docs.py. Do not edit. -->
# Error analysis: 30 failures on dev

**System:** the deployed system 6, served artifact `v2_s0`, Protocol B.

**What counts as a failure:** a dev query whose nDCG@10 is in the lowest fifth of all dev queries. Every dev query has at least one Exact product. Thirty of these queries were drawn at random (seed 0).

**How each one was labelled:** for every query, `python -m esci_search.failures` follows the best Exact product through each stage, from the BM25 list to the dense list, the fused list and the final order, and prints the top three products shown. The table is in `results/failures_dev.csv`.

The primary cause of each failure was assigned by reading these titles (`results/failure_causes_dev.csv`). This is a judgement by Claude, not by a person, and a second reader may group some cases differently.

**Why dev and not test:** labelling failures means reading queries and products closely. Doing that on test would turn it into a split we have looked at.

| Cause | Stage | Queries | Examples |
| --- | --- | --- | --- |
| label gap: shown products look relevant but carry no label | evaluation, not the system | 14 | `teen pj sets girl` (teen girl pyjama sets shown); `auto electrical` (ambiguous: books vs parts); `womens designer shirts and blouses` (blouses shown; "designer" not honoured) |
| misspelling changes the meaning | retrieval (spelling correction is out of scope) | 4 | `eroctic books` (books on eros shown); `green nithtlight` ("nithtlight": green flashlights shown); `guilt sets queens` ("guilt" for quilt: books shown) |
| identifier or name (model number, title, author, song) not found | retrieval | 6 | `cve28dp3nd1` (modem model number); `ed stack book` (book title); `epson xp255` (printer model) |
| fusion buries a product BM25 ranked high | fusion | 3 | `blackhead extractor b07smrmywf` (ASIN in query: BM25 rank 1, final 15); `burgundy pregnancy dress` (BM25 rank 8, dense 141); `fall oak triple bunk beds` (colour name "fall oak": BM25 11, fused 30) |
| reranker moves the Exact product out of the top 10 | reranker | 2 | `7-8 year old boy toys` (fused 9, final 19); `plus size straight leg slacks for women` (fused 6, final 12; jeans placed above slacks) |
| size or age attribute ignored | retrieval and reranker | 1 | `spiderman costume boys 8-10` (toddler costumes for "boys 8-10") |

## What this says

- **Almost half are not clearly failures.** The products shown look relevant but were never labelled. ESCI labels only products that Amazon's own search showed for the query, so most likely these were not shown. Protocol B scores them 0. This is the gap that condensed nDCG and the unjudged rate try to measure (D22), and only new labels can close it.
- **Retrieval is the main real cause.** Misspellings, model numbers, titles and author names fail in both retrievers: the lexical one needs the exact token, and the dense one does not know rare identifiers. Spelling correction is out of scope for this project. Identifier matching would need fields such as author or model, which the catalogue does not hold apart.
- **Fusion and reranking cause few of these failures.** In three cases, fusion pushed a product down that BM25 had ranked high, twice because the query held an identifier or a colour name. A cheap fix to test would be a higher BM25 weight when the query contains a token that looks like an identifier. The reranker moved an Exact product out of the top 10 twice.
- **Attributes such as size and age** are read by neither stage reliably. This came up once here, and more often in the products shown above the Exact one.
