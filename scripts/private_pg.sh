#!/bin/bash
set -eu
out=$1
export PATH=/usr/lib/postgresql/14/bin:$PATH
export PGHOST=$(mktemp -d /tmp/inferdb-socket.XXXXXX) PGPORT=55432 PGDATABASE=postgres PGUSER=postgres
export PGDATA="$PGHOST/db" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=1 LOKY_MAX_CPU_COUNT=4
initdb -U postgres -A trust --no-locale > "$out/initdb.log"
pg_ctl -l "$out/server.log" -o "-c listen_addresses='' -c unix_socket_directories=$PGHOST -c shared_preload_libraries=pgml" -w start
trap 'pg_ctl -m fast -w stop' EXIT
psql -X -v ON_ERROR_STOP=1 -c 'CREATE EXTENSION pgml' -c 'CREATE EXTENSION vector' -c 'select version()' -c 'select extname,extversion from pg_extension' > "$out/extensions.log"
python scripts/postgres.py "$out"
