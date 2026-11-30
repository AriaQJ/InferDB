#!/bin/bash
#SBATCH --job-name=inferdb-pg
#SBATCH --cpus-per-task=10
#SBATCH --mem=96G
#SBATCH --time=02:00:00
#SBATCH --output=runs/setup/slurm-%j.log
set -eu
out="$PWD/runs/postgres/$SLURM_JOB_ID"
mkdir -p "$out"
{ git -C upstream rev-parse HEAD; sha256sum scripts/postgres.py scripts/private_pg.sh; hostname; lscpu; scontrol show job "$SLURM_JOB_ID"; } > "$out/metadata"
rc=0
/usr/bin/time -v apptainer exec --cleanenv -B "$PWD:$PWD" --pwd "$PWD" data/images/authors.sif bash scripts/private_pg.sh "$out" > "$out/driver.log" 2>&1 || rc=$?
echo "$rc" > "$out/exit"
exit "$rc"
