#!/bin/sh
set -e
if [ ! -s "$PGDATA/PG_VERSION" ]; then
  until pg_basebackup -h db -U replicator -D "$PGDATA" -R -c fast; do
    sleep 1
  done
fi
exec postgres
