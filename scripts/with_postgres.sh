#!/usr/bin/env bash
# Start a private PostgreSQL on a Unix socket, run a command, stop it. No sudo, no open port.
set -eo pipefail  # no -u: the cluster profile reads unset variables
if ! command -v postgres >/dev/null; then  # on the cluster; a container has it on PATH
  type module >/dev/null 2>&1 || source /etc/profile >/dev/null 2>&1
  module load postgresql/16.0
fi
PG_BIN=$(dirname "$(command -v postgres)")
source "$(dirname "$0")/env.sh"
export PGDATA="${PGDATA:-$ESCI_WORK/pg/data}"
SOCK=$(mktemp -d /tmp/esci-pg.XXXXXX)
[ -f "$PGDATA/PG_VERSION" ] || "$PG_BIN/initdb" -U esci --auth=trust -E UTF8 --locale=C >/dev/null
"$PG_BIN/pg_ctl" -w -l "$PGDATA/server.log" start -o "-k $SOCK -c listen_addresses='' \
  -c shared_buffers=8GB -c work_mem=512MB -c maintenance_work_mem=4GB -c max_wal_size=16GB"
trap '"$PG_BIN/pg_ctl" -m fast stop >/dev/null' EXIT
export ESCI_DSN="host=$SOCK user=esci dbname=postgres"
"$@"
