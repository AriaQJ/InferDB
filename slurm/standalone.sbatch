#!/bin/bash
#SBATCH --job-name=inferdb-fraud
#SBATCH --cpus-per-task=10
#SBATCH --mem=24G
#SBATCH --time=01:00:00
#SBATCH --output=runs/setup/fraud-%j.log
set -eu
for model in LGBM XGB; do
    out="$PWD/runs/container_fraud/$SLURM_JOB_ID/$model"
    mkdir -p "$out"
    { git -C upstream rev-parse HEAD; hostname; lscpu; sha256sum scripts/fraud.py; } > "$out/metadata"
    rc=0
    /usr/bin/time -v apptainer exec --cleanenv -B "$PWD:$PWD" --pwd "$PWD" data/images/authors.sif python scripts/fraud.py "$model" "$out" >"$out/run.log" 2>&1 || rc=$?
    echo "$rc" > "$out/exit"
    if [ "$rc" != 0 ]; then exit "$rc"; fi
done
