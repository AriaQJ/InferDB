#!/bin/bash
#SBATCH --job-name=inferdb-rice
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --output=runs/setup/rice-%j.log
set -eu
out="$PWD/runs/rice/$SLURM_JOB_ID"
mkdir -p "$out"
{ hostname; git -C upstream rev-parse HEAD; sha256sum data/paper_data/rice/rice.csv; } > "$out/metadata"
rc=0
/usr/bin/time -v apptainer exec --cleanenv -B "$PWD:$PWD" --pwd "$PWD" data/images/authors.sif python scripts/rice.py "$out" > "$out/run.log" 2>&1 || rc=$?
echo "$rc" > "$out/exit"
exit "$rc"
