#!/usr/bin/env bash
# Run the CI gate for two commits on this machine.
# usage: local_gate.sh BASE_REF HEAD_REF OUT_DIR [BASE_ASSETS HEAD_ASSETS]
set -euo pipefail
source "$(dirname "$0")/env.sh"
assets="$ESCI_WORK/gate_assets_v2"; tmp=$(mktemp -d)
for side in base head; do
  ref=$1; [ $side = head ] && ref=$2
  mkdir -p "$tmp/$side"; git -C "$ESCI_REPO" archive "$ref" src packages scripts ci | tar -x -C "$tmp/$side"
done
bash "$tmp/base/scripts/gate.sh" "$tmp/base" "$tmp/head" "${4:-$assets}" "${5:-$assets}" "$3"
