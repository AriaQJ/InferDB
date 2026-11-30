#!/bin/bash
set -eu
: "${SLURM_JOB_ID:?run in a CPU allocation}"
model=$1
out=$2
shift 2
mkdir -p "$out"
attempt=$(date +%Y%m%dT%H%M%S)
log="$out/$attempt"
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 LOKY_MAX_CPU_COUNT=4
export UV_CACHE_DIR="$PWD/data/uv-cache"
{ date -Is; hostname; git -C upstream rev-parse HEAD; echo "slurm=$SLURM_JOB_ID cpus=$SLURM_CPUS_PER_TASK"; printf '%q ' uv run --no-project --python .venv/bin/python python scripts/fraud.py "$model" "$out" "$@"; echo; } > "$log.meta"
rc=0
/usr/bin/time -v uv run --no-project --python .venv/bin/python python scripts/fraud.py "$model" "$out" "$@" > "$log.log" 2>&1 || rc=$?
echo "$rc" > "$log.exit"
exit "$rc"
