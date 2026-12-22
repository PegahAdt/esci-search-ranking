| Cause | Stage | Queries | Examples |
| --- | --- | --- | --- |
| label gap: shown products look relevant but carry no label | evaluation, not the system | 14 | `teen pj sets girl` (teen girl pyjama sets shown); `auto electrical` (ambiguous: books vs parts); `womens designer shirts and blouses` (blouses shown; "designer" not honoured) |
| misspelling changes the meaning | retrieval (spelling correction is out of scope) | 4 | `eroctic books` (books on eros shown); `green nithtlight` ("nithtlight": green flashlights shown); `guilt sets queens` ("guilt" for quilt: books shown) |
| identifier or name (model number, title, author, song) not found | retrieval | 6 | `cve28dp3nd1` (modem model number); `ed stack book` (book title); `epson xp255` (printer model) |
| fusion buries a product BM25 ranked high | fusion | 3 | `blackhead extractor b07smrmywf` (ASIN in query: BM25 rank 1, final 15); `burgundy pregnancy dress` (BM25 rank 8, dense 141); `fall oak triple bunk beds` (colour name "fall oak": BM25 11, fused 30) |
| reranker moves the Exact product out of the top 10 | reranker | 2 | `7-8 year old boy toys` (fused 9, final 19); `plus size straight leg slacks for women` (fused 6, final 12; jeans placed above slacks) |
| size or age attribute ignored | retrieval and reranker | 1 | `spiderman costume boys 8-10` (toddler costumes for "boys 8-10") |
