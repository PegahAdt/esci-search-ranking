#!/usr/bin/env bash
# Store one system's ranking files. The producing commit and job go into the stored config.
# usage: record.sh RUN_DIR SYSTEM VARIANT ARTIFACT [SEED] [SPLIT] [PROTOCOLS] [extra flags]
set -euo pipefail
run=$1 system=$2 variant=$3 artifact=$4 seed=${5:-0} split=${6:-dev} protocols=${7:-"A B"}
shift $(( $# < 7 ? $# : 7 ))
cd "$ESCI_REPO"  # the results store lives there, also when the code runs from a snapshot
dir="$ESCI_WORK/runs/$run"
config=$(python -c 'import json,sys,pathlib; p=pathlib.Path(sys.argv[1]); print(json.dumps({"run": p.name, "producer": json.loads((p/"producer.json").read_text())}))' "$dir")
for protocol in $protocols; do
  ranking-eval evaluate "$dir/$split.$protocol.parquet" --qrels "$ESCI_WORK/data/${split}_qrels.parquet" \
    --protocol "$protocol" --system "$system" --variant "$variant" --artifact "$artifact" --seed "$seed" \
    --split "$split" --config "$config" "$@"
done
