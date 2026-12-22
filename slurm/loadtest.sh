#!/bin/bash
#SBATCH --constraint=turin
#SBATCH --job-name=esci-load --time=02:00:00 --nodes=2 --ntasks-per-node=1 --cpus-per-task=4 --mem=8192M
#SBATCH --output=%x-%j.out
# Server on the first node (4 cores, 8 GB), k6 on the second.
# usage: loadtest.sh ARTIFACT TAG "system[:threads[:variant]] ..." [run.py options]
set -eo pipefail
cd "${ESCI_SNAPSHOT:-$SLURM_SUBMIT_DIR}"
source scripts/env.sh
export PATH="$ESCI_WORK/tools/k6-v2.4.0-linux-amd64:$PATH"
artifact=$1 tag=$2 systems=$3; shift 3
nodes=($(scontrol show hostnames "$SLURM_JOB_NODELIST"))
port=$((20000 + SLURM_JOB_ID % 20000))
echo "job $SLURM_JOB_ID commit ${RANKING_EVAL_COMMIT:-live tree} server ${nodes[0]} client ${nodes[1]}"
srun -N1 -n1 -w "${nodes[0]}" lscpu | grep 'Model name'
# Copy to node storage first, as an EC2 instance would have local disk.
export ARTIFACT_SOURCE="$ESCI_WORK/serving/$artifact" IMAGE="$ESCI_WORK/esci-search.tar" PORT=$port
srun -N1 -n1 -w "${nodes[0]}" bash -lc 'mkdir -p $SLURM_TMPDIR/a && cp -rL $ARTIFACT_SOURCE/. $SLURM_TMPDIR/a/'
for item in $systems; do
  IFS=: read -r system threads variant <<<"$item"; threads=${threads:-1}
  export SYSTEM=$system THREADS=$threads VARIANT=$variant
  srun -N1 -n1 -w "${nodes[0]}" --overlap bash -c 'python -m esci_search.loadtest_variant "$ARTIFACT_SOURCE" "$SLURM_TMPDIR/a" $VARIANT'
  srun -N1 -n1 -w "${nodes[0]}" --overlap bash -lc '
    module load podman/5.7.1
    P="podman --root $SLURM_TMPDIR/pr --runroot $SLURM_TMPDIR/prr --storage-driver overlay --storage-opt overlay.ignore_chown_errors=true"
    $P image exists localhost/esci-search:dev || $P load -q -i $IMAGE
    $P image inspect --format "image {{.Id}} commit {{index .Labels \"commit\"}}" localhost/esci-search:dev
    exec $P run --rm --replace --name api --user 0 --network host -v $SLURM_TMPDIR/a:/artifact:ro \
      -e ESCI_SYSTEM=$SYSTEM -e ESCI_THREADS=$THREADS -e ESCI_RATE_PER_MINUTE=0 -e ESCI_MAX_CONCURRENT=400 \
      localhost/esci-search:dev uvicorn esci_search.serving.app:app --host 0.0.0.0 --port $PORT --no-access-log --log-level warning' &
  server=$!
  srun -N1 -n1 -w "${nodes[1]}" --overlap python loadtest/run.py --url "http://${nodes[0]}:$port" --label "$system threads=$threads${variant:+ $variant}" \
    --queries "$ESCI_WORK/data/dev_queries.json" --out "$ESCI_WORK/runs/loadtest/$tag.$system.t$threads${variant:+.$variant}.json" "$@"
  kill $server; wait $server || true; sleep 5
done
