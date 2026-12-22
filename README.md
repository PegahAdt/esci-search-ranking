<!-- Generated from docs/templates/README.md by scripts/render_docs.py. Do not edit. -->
# ESCI product search: retrieve, rerank, measure

A product-search ranking system on the [Amazon Shopping Queries Dataset](https://github.com/amazon-science/esci-data) (ESCI), US English, 1,215,854 products.

- **Retrieve:** tuned BM25 and a fine-tuned bi-encoder, fused.
- **Rerank:** the top 25 with a cross-encoder distilled from a larger teacher.
- **Serve:** on CPU, with per-stage timings, Prometheus metrics, a load test and a CI regression gate.

The main deliverable is the measurement: [`ranking-eval`](packages/ranking-eval/README.md) computes every number with an interval, compares systems with paired tests, and refuses the test split without a logged reason.

The test split was evaluated once, after the plan was fixed in [`docs/PREREGISTRATION.md`](docs/PREREGISTRATION.md) and tagged `freeze` in the original development history, which is not included here (one later read of test query text is disclosed in D30). Every number in this file is filled in from `results/results.sqlite` by `scripts/render_docs.py`.

## Results on the test split

Search over the whole catalogue (Protocol B). Products nobody labelled count as 0, so labelling more of them could move `ndcg@10` up or down. `unjudged@10` shows how much of the top 10 had no label. The condensed value leaves unlabelled products out.

| System | Seeds | ndcg@10 | ndcg@10_condensed | irrelevant@5 | unjudged@10 |
| --- | --- | --- | --- | --- | --- |
| 0 bm25_top50_shuffled | 3 | 0.0924 [0.0902, 0.0947] | 0.4357 [0.4296, 0.4417] | 0.0132 [0.0122, 0.0142] | 0.8610 [0.8577, 0.8645] |
| 1 bm25_tuned | 1 | 0.2870 [0.2811, 0.2929] | 0.5504 [0.5443, 0.5564] | 0.0273 [0.0254, 0.0293] | 0.6980 [0.6920, 0.7041] |
| 2 bge_zero | 1 | 0.2725 [0.2668, 0.2784] | 0.5902 [0.5843, 0.5964] | 0.0189 [0.0174, 0.0205] | 0.7296 [0.7240, 0.7351] |
| 3 bm25_minilm_tuned | 1 | 0.3067 [0.3006, 0.3127] | 0.5554 [0.5493, 0.5613] | 0.0276 [0.0257, 0.0296] | 0.6791 [0.6731, 0.6853] |
| 4 fused | 3 | 0.3402 [0.3341, 0.3464] | 0.6567 [0.6512, 0.6624] | 0.0217 [0.0201, 0.0233] | 0.6689 [0.6629, 0.6748] |
| 5 fused_teacher | 3 | 0.3609 [0.3547, 0.3672] | 0.6666 [0.6611, 0.6723] | 0.0189 [0.0174, 0.0204] | 0.6623 [0.6563, 0.6682] |
| 6 fused_student | 3 | 0.3525 [0.3464, 0.3586] | 0.6641 [0.6585, 0.6697] | 0.0197 [0.0181, 0.0212] | 0.6669 [0.6610, 0.6728] |
| 7 gated_student | 3 | 0.3504 [0.3442, 0.3565] | 0.6636 [0.6580, 0.6692] | 0.0198 [0.0183, 0.0213] | 0.6682 [0.6623, 0.6741] |

Values are means over queries, averaged over seeds where there are several, with 95% bootstrap intervals over queries.

**Systems**

- 0: random order of BM25's top 50.
- 1: BM25, tuned on dev.
- 2: BGE bi-encoder, off the shelf.
- 3: BM25 with an off-the-shelf MiniLM reranker, depth 50.
- 4: BM25 fused with our fine-tuned bi-encoder.
- 5: 4 reranked by the teacher, which runs offline only.
- 6: 4 reranked by the distilled student, depth 25. **This is the deployed system**: the one the serving container was load-tested with. It has no public URL (D02).
- 7: 6 with a gate that skips reranking for some queries.

| Pre-registered comparison | a − b [95% CI], p |
| --- | --- |
| 7 vs 3: full system vs strong cheap baseline | +0.0437 [+0.0400, +0.0474], p = 0.0001 |
| 4 vs 2: fine-tuned and fused vs off-the-shelf | +0.0677 [+0.0641, +0.0712], p = 0.0001 |
| 6 vs 5: student vs teacher (margin 0.005) | -0.0084 [-0.0100, -0.0069], p = 0.0001 |
| 7 vs 6: with vs without the gate (margin 0.005) | -0.0021 [-0.0029, -0.0014], p = 0.0001 |

- **7 vs 3, supported.** The full system beats the strong cheap baseline, by far more than the spread between seeds.
- **4 vs 2, supported.** Fine-tuning and fusion beat the off-the-shelf bi-encoder.
- **6 vs 5, not met.** The student is worse than the teacher by more than the 0.005 margin. The whole interval lies below −0.005.
- **7 vs 6, met, but the gate is not deployed.** The gate stays within the margin and uses less CPU. On dev, though, reranking fewer products for every query did at least as well at the same cost (D28).

## Quality against latency

![nDCG@10 on test against p95 latency at 5 clients](docs/figures/systems.svg)

The latency comes from the container image on 4 cores of an AMD EPYC node, with 5 clients sending requests from another machine. The budget is 500 ms at p95. The deployed system:

- **p95:** 479 ms after the freeze. The run before it measured 456 ms. Each run has one repeat per load level, so treat the margin to 500 ms as thin.
- **CPU:** 0.23 s per query.
- **Sustainable throughput:** 13.4 requests per second.

The figure plots the run before the freeze. The cheap baseline with a reranker (system 3) has a p95 of 628 ms and misses the budget. All rows are in `python scripts/latency_table.py final`.

## Try it

On Linux, macOS or WSL, you need [uv](https://docs.astral.sh/uv/), about 8 GB of RAM and 3.1 GB of disk for the [models and indices](https://huggingface.co/PegahAryadoost/esci-search-ranking).

```bash
git clone https://github.com/PegahAdt/esci-search-ranking && cd esci-search-ranking
uvx hf download PegahAryadoost/esci-search-ranking --local-dir artifact
ESCI_ARTIFACT=artifact ESCI_THREADS=1 uv run --locked --no-dev uvicorn esci_search.serving.app:app --port 8000
```

Or run it in Docker instead of the last line:

```bash
docker build -t esci-search -f deploy/Dockerfile .
docker run --rm -p 8000:8000 -e ESCI_THREADS=1 -v "$PWD/artifact:/artifact:ro" esci-search
```

When the server says it is running, search from another terminal:

```bash
curl -s "http://127.0.0.1:8000/search?q=wireless+earbuds+for+running&k=3"
```

Response, warm, abridged to two results ([full](docs/evidence/api-example.md)):

```json
{
 "query": "wireless earbuds for running",
 "system": "fused_ce",
 "reranked": true,
 "gate_probability": null,
 "results": [
  {
   "rank": 1,
   "product_id": "B07KR62YBD",
   "title": "Bluetooth Headphones, Wireless Earbuds for Running, Noise Cancelling Headsets for Workout, Sports Earphones Bluetooth 5.0 with Mic, Best Beats Waterproof Cordless Sports Ear Buds for Gym Jogging",
   "score": 0.087121
  },
  {
   "rank": 2,
   "product_id": "B085X1HB1Y",
   "title": "Bluetooth Running Headphones Workout Earbuds Wireless Earphones Stereo Sweatproof Wireless Earbuds with Mic Noise Cancelling Headset for Workout, Running, Gym, 15 Hours Play Time (Modern)…",
   "score": 0.083333
  }
 ],
 "timings_ms": {
  "bm25": 2.951,
  "encode": 37.367,
  "ann": 3.912,
  "fuse": 0.241,
  "rerank": 274.497,
  "total": 318.971
 }
}
```

There is no public URL, because there were no AWS credentials (D02). `deploy/ec2.sh` is the one-command deployment, and it is not verified.

## Reproduce one row

From a fresh clone, in a clean container that holds only PostgreSQL 16 and uv:

```bash
sbatch slurm/reproduce.sh $(git rev-parse HEAD)    # on a SLURM cluster with Podman
# elsewhere: build deploy/reproduce.Containerfile and run scripts/reproduce.sh /path/to/clone inside it
```

The script works through these steps:

1. Download ESCI.
2. Load it into PostgreSQL with the integrity and leakage checks, then make the splits.
3. Build BM25 with the committed settings and rank the dev queries.
4. Evaluate into an empty store, and compare with the committed value for system 1, dev, Protocol B.

The last run reproduced 0.2849 (committed 0.2849) in 718 seconds from clone to result.

## What is where

| Path | What |
| --- | --- |
| `packages/ranking-eval/` | the harness: metrics, statistics, results store, test lock, CLI |
| `src/esci_search/` | data, BM25, bi-encoder, cross-encoders, fusion, gate, serving |
| `sql/` | PostgreSQL schema, splits, integrity and leakage checks |
| `scripts/final_systems.sh` | the procedure that ran once on test, rehearsed on dev |
| `docs/REPORT.md` | the write-up, including what did not work |
| `docs/DECISIONS.md` | every decision made along the way |
| `results/index.html` | static results page |

## Limitations

- **Offline only.** No clicks, no users, no A/B test.
- **Incomplete labels.** Only products that Amazon's search showed were labelled, so full-corpus metrics favour systems that stay close to it (D22).
- **One language, one machine type.** US English only. Latency was measured on one kind of CPU node, not on the cloud instance whose price is used for cost.
- **Three seeds** per trained system.
- **Not run for real.** The pull-request regression gate and the public deployment are written, but have not been run on GitHub or AWS.

## Licence

Code: Apache-2.0. ESCI: Apache-2.0. Models: `BAAI/bge-base-en-v1.5` (MIT), `cross-encoder/ms-marco-electra-base` and `cross-encoder/ms-marco-MiniLM-L12-v2` (Apache-2.0).
