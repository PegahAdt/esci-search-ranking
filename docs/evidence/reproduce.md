# Reproducing one row from a fresh clone

Command: `sbatch slurm/reproduce.sh 4b51046`, SLURM job 12331211, 2026-12-21.

- A fresh `git clone` of the repository.
- A container built from `deploy/reproduce.Containerfile`: PostgreSQL 16 and uv, nothing else.
- 8 cores and 48 GB of a compute node.

Six attempts failed before this run, on things the clean container lacks and our machine had: git, curl, a CA bundle, a URL for the one file that is not in Git LFS, and the PostgreSQL driver outside the training dependencies. Each was fixed in the code. That is what this test is for.

```
[1s] environment from uv.lock
[277s] download ESCI
/tmp/home/work/data/raw/shopping_queries_dataset_products.parquet 1108857465 bytes
/tmp/home/work/data/raw/shopping_queries_dataset_examples.parquet 51286808 bytes
[430s] PostgreSQL: load, split, check, export
[502s] slices
[578s] BM25 index: title_brand, k1=0.3, b=1.0
tokenized title_brand in 21s
[615s] rank dev
[627s] evaluate into an empty store
reproduced 0.2849 [0.2726, 0.2973], committed 0.2849 [0.2726, 0.2973]
[637s] done
wall clock, clone to result: 718s
```
