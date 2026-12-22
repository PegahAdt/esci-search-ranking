#!/usr/bin/env bash
# Train one bi-encoder arm for one seed, embed the catalogue, write ranking files.
# usage: bi_pipeline.sh CONFIG SEED [splits...]
set -euo pipefail
config=$1 seed=$2; shift 2
name=$(python -c 'import sys,yaml; print(yaml.safe_load(open(sys.argv[1]))["name"])' "$config")_s$seed
out="$ESCI_WORK/runs/$name"
if [ -f "$out/config.yaml" ] && ! python -c '
import sys, yaml, pathlib
from esci_search.config import BiConfig, load
sys.exit(load(BiConfig, pathlib.Path(sys.argv[1])) != load(BiConfig, pathlib.Path(sys.argv[2])))' "$config" "$out/config.yaml"; then
  echo "$out was trained with another config" >&2; exit 1
fi
[ -f "$out/run.json" ] || python -m esci_search.train_bi "$config" --seed "$seed"
splits=(); for s in "${@:-dev}"; do splits+=(--split "$s"); done
python -m esci_search.encode --model "$out" --name "$name" "${splits[@]}"
