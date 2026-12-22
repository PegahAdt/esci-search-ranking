#!/bin/bash
#SBATCH --constraint=turin
#SBATCH --job-name=esci-api --time=00:30:00 --cpus-per-task=4 --mem=8192M
#SBATCH --output=%x-%j.out
# Start the serving image on one artifact and record real responses for the README.
# usage: api_example.sh ARTIFACT OUT_FILE
set -eo pipefail
module load podman/5.7.1
mkdir -p "$SLURM_TMPDIR/a" && cp -rL "${ESCI_WORK:?set ESCI_WORK}/serving/$1/." "$SLURM_TMPDIR/a/"
P="podman --root $SLURM_TMPDIR/pr --runroot $SLURM_TMPDIR/prr --storage-driver overlay --storage-opt overlay.ignore_chown_errors=true"
$P load -q -i ${ESCI_WORK:?set ESCI_WORK}/esci-search.tar >/dev/null
$P run --rm --name api --user 0 --network host -v "$SLURM_TMPDIR/a:/artifact:ro" -e ESCI_THREADS=1 \
  localhost/esci-search:dev uvicorn esci_search.serving.app:app --host 127.0.0.1 --port 8000 --log-level warning &
server=$!
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY
for _ in $(seq 300); do curl -fs http://127.0.0.1:8000/healthz >/dev/null && break; sleep 1; done
# The first queries after start-up are slower (first use of each code path); three other queries go first.
for q in "usb c cable" "running shoes" "garden hose"; do curl -s "http://127.0.0.1:8000/search?q=${q// /+}" >/dev/null; done
{
  echo '$ curl -s "http://127.0.0.1:8000/healthz"'; curl -s http://127.0.0.1:8000/healthz; echo
  echo '$ curl -s "http://127.0.0.1:8000/search?q=wireless+earbuds+for+running&k=3"'
  curl -s "http://127.0.0.1:8000/search?q=wireless+earbuds+for+running&k=3" | python3 -m json.tool
  echo '$ curl -s "http://127.0.0.1:8000/metrics" | grep -E "^search_(requests|refused)_total"'
  curl -s http://127.0.0.1:8000/metrics | grep -E "^search_(requests|refused)_total"
} > "$2"
kill $server; wait $server || true
cat "$2"
