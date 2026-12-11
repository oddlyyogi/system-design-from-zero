#!/bin/sh
set -e
psql -v ON_ERROR_STOP=1 -U postgres \
  -c "CREATE USER replicator WITH REPLICATION PASSWORD 'replica'"
echo "host replication replicator all scram-sha-256" \
  >> "$PGDATA/pg_hba.conf"
