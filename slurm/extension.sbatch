#!/bin/bash
#SBATCH --cpus-per-task=4
#SBATCH --mem=12G
#SBATCH --time=00:45:00
set -eu
out="runs/sparsity/$SLURM_JOB_ID"
mkdir -p "$out"
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 LOKY_MAX_CPU_COUNT=4
{ hostname; git -C upstream rev-parse HEAD; sha256sum scripts/extension.py; } > "$out/meta"
rc=0
/usr/bin/time -v uv run --no-project --python .venv/bin/python python scripts/extension.py "$out" >"$out/log" 2>&1 || rc=$?
echo "$rc" > "$out/exit"
exit "$rc"
