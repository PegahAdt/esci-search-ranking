# Decisions

Format: options, choice, reason, what would change our mind.

## D01. Latency budget (fixed before any latency was measured)
End-to-end p95 of **500 ms at 5 concurrent closed-loop clients** on the serving target in D02. It does not move.

## D02. Serving target without AWS
- **Options:** shared login node; SLURM allocation of 2, 4 or 8 cores.
- **Choice:** a SLURM CPU allocation of **4 physical cores (EPYC Turin, SMT off) and 8 GB RAM**, with the load generator on a different node. Cost per 1k queries is a *projection* using the public on-demand price of `c7i.2xlarge` in ca-central-1 (8 vCPU, which is 4 physical cores), recorded in `configs/serving_price.yaml`.
- **Reason:** EC2 x86 vCPUs are hyperthreads, so pricing 4 physical cores as a 4-vCPU instance would understate the cost by about half.
- **Would change our mind:** AWS credentials. Then run `deploy/ec2.sh` and measure on the real instance.
- **Caveat:** Turin cores are newer than the Sapphire Rapids cores in c7i, so EC2 latency will probably be worse than ours.

## D03. No GitHub access
Local repo with one branch per phase, merged with `--no-ff` after the local gate and an independent review. Workflows are written but `NOT VERIFIED`.

## D04. Which protocol carries the primary comparisons
- **Options:** Protocol A, Protocol B, or both.
- **Choice:** **Protocol B nDCG@10** is primary for 7 vs 3, 6 vs 5, 7 vs 6 and 4 vs 2. Protocol A is reported for each as secondary.
- **Reason:** B is the system a user would meet. A cannot show a retrieval gain at all. The price is that B's absolute values are lower bounds, because unjudged items score 0.
- **Would change our mind:** nothing now. It is fixed before any model is evaluated.

## D05. Where files live
Code and results are in the repo on /project. The venv, data, models, indices and runs are in `$ESCI_WORK`, because the group file quota on /project is nearly full.

## D06. uv-managed Python instead of cluster modules
The lockfile then describes the real environment and works outside this cluster. Only PostgreSQL and Podman come from modules.

## D07. Commit identity
Commits use a neutral local identity. No personal email address is written into history. The owner sets their own before pushing.

## D08. Density slice is not terciles
- **Finding:** 72.5% of train queries have exactly 16 judgments and 11.5% have exactly 40, so equal thirds do not exist.
- **Choice:** groups `<=16`, `17-39`, `40+`.
- **Would change our mind:** nothing; this is a property of ESCI.

## D09. Brand rule
- A phrase counts as a brand if at least 5 US products carry it as `product_brand` and at least half of the titles containing it belong to that brand. This drops brands such as "Black" that are ordinary words.
- Precision was checked on 100 flagged dev queries **by Claude, not by a person** (`results/brand_rule_check.csv`). Recall was not measured: "generic" still contains queries with small brands.

## D10. BM25 tokens
One-character tokens are kept ("size 8", "c battery"); the bm25s default drops them. English stopwords and the Snowball stemmer are used. A query left with no tokens returns no BM25 results instead of raising.

## D11. Reranker reads title + brand; the bi-encoder also reads bullets
- **Options:** title; title + brand; title + brand + bullets.
- **Choice:** title + brand, at most 80 tokens, for rerankers. Title + brand + bullets, at most 128 tokens, for product embeddings.
- **Reason:** embeddings are computed offline, so long text is free at query time. The reranker pays per token on every request: and its cost grows at least in proportion to length. Titles with bullets are several times longer than title + brand.
- **Would change our mind:** the product-text ablation in Phase 5 showing a gain that is worth that cost.

## D12. BM25 grid extended
The first grid was best at its corner (k1 = 0.3, b = 0.75), so a second grid searches lower k1 and higher b. All settings tried are kept in `results/bm25_tuning_*.csv`. The selection metric is Protocol B nDCG@10 on dev.

## D13. Protocol B is evaluated on the first 200 products
Condensed nDCG rises with list length alone, so every system is cut at the same depth.

## D14. Load the whole artifact at startup, no memory-mapping
- **Finding:** with a cold page cache on a network filesystem, the first queries spent most of their time waiting for product text to be read from disk, not computing.
- **Choice:** read everything into RAM at startup. The artifact is under 2 GB and the target has 8 GB. Memory-mapping HNSW is therefore not needed.

## D15. INT8 scores depend slightly on the batch
Dynamic quantisation chooses its input range per batch, so a product's score can move a little with its neighbours. Offline evaluation uses the same class, batch size and grouping as the API, so the effect is inside the reported numbers.

## D16. What the regression gate compares, and with what
- Both sides run in one job, each with its own code, assets and lockfile. INT8 results and speed depend on the CPU, so Irrelevant@5 and p95 are compared with the base branch, not with a stored number.
- nDCG@10 is compared with the base branch and with the committed baseline, so small losses cannot add up.
- Besides the judged pool, the gate runs the complete search over a small catalogue. The first version did not, and an independent review showed that breaking retrieval went unnoticed.
- The measuring code, thresholds and baseline come from the base branch, and gate files must change in their own pull request.

## D17. efSearch = 800 (replaced by D27)
The first setting (400) lost more nDCG@10 against exact search than our own 0.005 margin allows. The higher setting costs under a millisecond more per query.

## D18: The teacher reads bullet points
Dev, Protocol A, one seed each: the variant with title, brand and bullet points at 256 tokens ranks best, title and brand at 80 tokens comes second (numbers in the results store). The teacher only runs offline, so its cost does not matter for serving. The students still read title and brand at 80 tokens, because they run inside each request. The labels-only controls read exactly the same text as the distilled students, so the comparison stays fair.

## D19: The gate checks each retriever alone
The demonstration with a deliberately broken BM25 query passed the gate: after fusion the dense list covered for it, and search nDCG@10 fell by less than the limit. The limit stays as it is. The gate now also compares each retriever's own Recall@100 under the same limit, and a stage missing from the change counts as 0.

## D20: Bi-encoder and fusion settings
- **Bi-encoder:** negatives mined again with the fine-tuned model (`bi_self`), the best arm on dev. Seeds 1 and 2 repeat the whole chain: train on BM25 negatives, mine, train again.
- **Fusion:** RRF with k = 20 and dense weight 2, one setting for all arms. In a grid of 15 settings per arm it is among the best three for four of the five and never far behind. All settings are in `results/fusion_tuning_*.csv`. Neighbouring settings differ by less than the interval of a single system, so the choice matters little.
- **Risk:** the settings were chosen on dev, so dev numbers for system 4 are slightly optimistic. Test decides.

## D21: What a seed varies
- **Ablations on dev:** all rerankers rank the same candidates (tuned BM25 fused with `bi_self` seed 0). Seeds vary the reranker only, so the arms differ in nothing else.
- **Systems 4 to 7, final numbers:** seed s means the whole chain: bi-encoder s, its index, reranker s, gate s. One exception: the unlabelled candidates that `st6_cand` trains on come from the seed 0 first stage for every seed. The seed spread then covers every trained part. The deployed artifact is seed 0, chosen before any result was compared.

## D22: Rerank depth 25, and what Protocol B can and cannot see
- **Finding (dev, PyTorch):** when the reranker alone decides the order, Protocol B nDCG@10 is best at depths 10 to 25 and falls as reranking goes deeper, while condensed nDCG@10 rises, Irrelevant@5 falls and Unjudged@10 rises. When the first-stage order keeps weight 1 (the served setting, D23), nDCG@10 is flat from depth 25 on. All depths are in the results store.
- **Two explanations that our data cannot separate:**
  1. Deeper reranking brings up relevant products nobody labelled, and the metric gives them 0. The labels come from products Amazon's own search showed, so the metric favours systems that stay close to it.
  2. The reranker was trained on judged pools only and wrongly promotes products unlike those it has seen. Condensed nDCG and Irrelevant@5 cannot show this, because both ignore unlabelled products.
- **Choice:** serve depth 25, because of cost. It is as good as any deeper setting on the metric fixed in advance and needs half the time of depth 50. The metric is not changed: condensed nDCG and the unjudged rate are printed beside it.
- **Caveat:** choosing the first-stage weight on raw Protocol B nDCG@10 also favours staying close to Amazon's ranking.
- **Would change our mind:** labels for the unjudged products in the top 10.
- An independent review pointed out that an earlier version of this entry presented explanation 1 as established.

## D23: Two changes after the first student results
- **Finding (dev):** on the judged pool the distilled students looked good, but in Protocol B at depth 25 the best one ranked below no reranking at all.
- **Change 1, keep part of the first order.** The final order is the reciprocal rank fusion of the reranked order and the order the products came in, with one weight tuned on dev. It costs no time. The baseline (system 3) gets the same option and its own tuned weight, otherwise 7 vs 3 would be unfair.
- **Change 2, a new arm (`st6_cand`).** The other students only ever saw judged products. This one also sees unlabelled first-stage candidates of the train queries, scored by the teacher. The label loss skips them. Labels alone cannot use such products, so this is something only a teacher can add.
- **Honesty note:** both changes were made after seeing dev results, so they are exploratory on dev. The planned arms are all still reported. Test has not been used.

## D24: Settings of the baseline, system 3
Depth and first-stage weight were tuned for system 3 on the same grid as for our rerankers (`results/rerank_tuning_*.csv`). It is served at depth 50 with weight 0.25. Depth 100 scores slightly higher on dev but costs twice the time, and system 3 already misses the latency budget. The depth 100 variant is recorded as well, so 7 vs 3 can be read against the strongest version of the baseline.

## D25: What the Phase 4 review changed
- **6 vs 5 was about to be unfair.** The final script gave the student the first-stage weight and left it at 0 for the teacher. On dev this mismatch alone turned "not non-inferior" into "non-inferior". Depth, weight and k are now read from the served artifact for every reranker.
- **A check before the test split is opened** (`esci_search.preflight`): artifacts, models, equal settings, pre-registration and the freeze tag.
- **The labels-only control is part of the final run**, so "did the teacher help" is answered on test and not only on the split where arms were chosen.
- **The regression gate** now computes metrics with the base branch's harness, on the base branch's queries and labels. Before, a pull request brought its own. Harness changes need their own pull request. New model assets may still come with code, because they no longer carry the questions or the answers.

## D26: The student is `st6_cand`
Half of the teacher's layers, both distillation losses, plus unlabelled first-stage candidates scored by the teacher. It has the highest dev values of all students in both protocols. In Protocol B its lead over `st6_both` lies inside the seed spread, so the unlabelled candidates are not shown to help there. The gain over the labels-only control is well outside it. At depth 25 a first-stage weight of 1 is the best on the grid for the student and for the teacher, so systems 5 to 7 share one setting. The grids are in `results/rerank_tuning_*.csv`. The quarter-size students rank clearly worse, so size was not traded for speed.

## D27: A more accurate served first stage (replaces D17)
- **Finding (dev):** the served first stage lost more nDCG@10 against PyTorch and exact search than our own 0.005 margin would tolerate for a claim of equal quality. The index caused about two thirds of the loss and the INT8 query encoder the rest (`serving_loss/*` in the results store).
- **Choice:** HNSW over 16-bit floats with M = 48, efConstruction = 400, efSearch = 1600, and the query encoder in fp32. The remaining loss is about 0.001. The cost is about 25 ms of CPU per query and about 1.4 GB of RAM.
- **Why not INT8 everywhere:** one short query per request is cheap to encode exactly. The reranker, which takes most of the time, stays INT8.
- **Fairness:** the zero-shot bi-encoder (systems 2 and 3's artifact) gets the same index settings and precision.

## D28: The gate is not deployed
- **Finding (dev, seed 0, artifact `v2_s0`):** at equal CPU cost the gate scored below a fixed shallower depth at every rerank rate between 0 and 1. Two of the nine intervals exclude 0, without correction for nine looks, and none allows the gate more than about 0.0014 nDCG@10. Against random routing we found no detectable gain. That is not proof of no gain: the intervals still allow about 0.003.
- **Why it matters:** a fixed depth is simpler than a gate and was at least as good here.
- **Boosting** did not predict the benefit better than logistic regression, and the AUC of both is about 0.6.
- **The oracle curve** is much higher, but it picks the better ranking in hindsight, including differences that are only label noise. It does not show how much a real router could gain.
- **Choice:** system 6 is deployed, as the brief says for this outcome. System 7 is still run on test, because its comparisons were fixed in advance.
- All values are in `results/gate_tradeoff_dev.csv`.

## D29: What the pre-freeze review changed
The independent review found nothing serious. These minor points were fixed before the freeze:
- **6 vs 3 was missing.** The deployed system is now compared with the strong baseline, at both of its depths.
- **`freeze` covered code only.** `configs/frozen.json` now holds a checksum of every model and served file, and the final script refuses to run if one changed or if the running code is not the tagged commit.
- **"Did the teacher help" mixed three changes.** The final student also trains longer and starts from the teacher's layers. Two more arms run on test, which differ in the teacher's scores alone.
- **Non-inferiority rows** are decided by the lower bound only, not by the seed spread.
- **ECE** now has an interval.

Left open: on GitHub a pull request can edit the workflow file that runs its own checks. The gate protects against accidents, not against a determined author. Before others contribute, require owner review for `.github/` and `scripts/gate*`.

## D30: A second test access, after the run
After the single run had been recorded, `near_duplicates --final` read the test split once more, to count test queries that nearly repeat a train query. This access was not in the pre-registration. It is in `results/test_access.jsonl` (commit 48770ef).
- **What it read.** It read the test query text. The loader it used also read the test judgments file into memory; those judgments were not used. The code now reads the queries file only.
- **What changed because of it.** Nothing. No config, model, threshold or document claim was chosen from it, and every test result in the store comes from commit 00b46c8.
- **Why it is disclosed.** "Test was opened once" is true of the evaluation, but not of every read. The documents say "evaluated once" and name this access.

## Open minor findings (Phase 7-8 review)
- The handoff note said our systems leave no more of the top 10 unlabelled than the baselines. The numbers beside it are placeholders, but the comparison itself is typed. It holds on dev and test for systems 4, 6 and 7 against 1, 2 and 3.
- The post-freeze load tests ran at commits after `freeze` (the gated one at 576485d). Only documents, reproduction and example scripts, a git-less guard in the harness and the near-duplicate script changed after `freeze`, and every served file matches `configs/frozen.json`.

## Ideas not pursued
