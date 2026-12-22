#!/usr/bin/env bash
# Build the serving image from the current commit and save it for the compute nodes.
set -eo pipefail
type module >/dev/null 2>&1 || source /etc/profile >/dev/null 2>&1
module load podman/5.7.1
source "$(dirname "$0")/env.sh"
[ -z "$(git -C "$ESCI_REPO" status --porcelain -- . ':!results')" ] || { echo "commit first" >&2; exit 1; }
commit=$(git -C "$ESCI_REPO" rev-parse HEAD)
context=$(mktemp -d); store=/tmp/$USER-esci-podman; mkdir -p "$store"
git -C "$ESCI_REPO" archive "$commit" | tar -x -C "$context"
P="podman --root $store/root --runroot $store/run --storage-driver overlay --storage-opt overlay.ignore_chown_errors=true"
$P build -q --label "commit=$commit" -t localhost/esci-search:dev -f "$context/deploy/Dockerfile" "$context"
$P save -q -o "$ESCI_WORK/esci-search.tar.new" localhost/esci-search:dev
mv "$ESCI_WORK/esci-search.tar.new" "$ESCI_WORK/esci-search.tar"
echo "image for $commit saved"
