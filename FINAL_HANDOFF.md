# InferDB course reproduction

**Status.** The selected standalone benchmarks, PostgreSQL comparison, smoke test, warm sensitivity and width sweep finished with exit code 0. The compiled [seven-page report](report/main.pdf) and [eleven-slide presentation](presentation/slides.pdf) are ready for review. The [editable slide source](presentation/slides.tex), [speaker notes and Q&A](presentation/SPEAKER_NOTES.md), [report source](report/main.tex), and [bibliography](report/references.bib) are included. The archived outputs below document the completed evaluation.

## What was measured

|Paper target|Coverage and result|
|---|---|
|Table 1|Fraud/LGBM, original image. Single-row pipeline 54.19 ± 79.03 ms, InferDB 0.02325 ± 0.00121 ms across five ten-row reports. Published means 50 and 0.02 ms. Mean elapsed index construction 13.20 s; upstream overlapping table formula 18.19 s versus 22 s published. One teacher fit per configuration.|
|Table 2|Fraud/LGBM macro F1 0.9386 → 0.8984, Fraud/XGB 0.9426 → 0.9043, Rice/XGB 0.9992 → 0.9354. All twelve Fraud macro F1, recall and precision results agree at published precision. Rice's teacher rounds to 1.00 versus 0.99 published.|
|Table 3|Fraud/XGB, 85,443 rows per report. PGML 2,336.77 ± 13.26 ms, InferDB 70.11 ± 1.07 ms, 33.3× versus about 37× from the rounded paper totals. Model proxy 615,337 B; prediction table with indexes 212,992 B. PGML scaling took 890.82 ms versus 70 ms published.|
|New paired test|Fraud/LGBM, 32 warm-up rows followed by 640 matched test rows across five blocks. Mean complete-call latency 12.64 ms versus 0.0586 ms, about 216×. Different sampling, call boundaries and order from Table 1.|
|New width sweep|Native Fraud/XGB. From four to eight features: 1,567 → 80,481 occupied keys; 48 → 22,285 test misses; macro F1 0.8991 → 0.8919; embedding plus lookup 18.54 → 37.15 µs. No Digits experiment was run.|

Speedups are ratios of comparable mean latencies, and ± denotes sample standard deviation of repeated reports. The database comparison covers stage execution on prepared relations. PGML and the Python teacher fit separately. A majority of the standalone pipeline time in the first five-report mean can come from the first ten calls. Thus the result supports faster lookup but does not establish a deployment-wide speedup. Positive-class database recall was the same at 110/136, with six false alarms for PGML and 27 for InferDB.

## Evidence and locations

- [Comparison and discrepancies](results/PAPER_COMPARISON.md), [machine-readable comparisons](results/comparison.csv), [standalone data](results/standalone.csv), [width data](results/sparsity.csv), [vector figures](results/figures/).
- [Smoke test only](runs/smoke_test/lgbm/), [official-image Fraud](runs/container_fraud/50161399/), [official-image Rice](runs/rice/50161399/), [PGML and InferDB database outputs](runs/postgres/52354365/).
- [Native Fraud sensitivity](runs/standalone/), [matched warm rows](runs/warm/50161399/), [width sweep](runs/sparsity/50161399/). Each successful main configuration has five report CSVs or a five-row CSV per database method. The width sweep has one pass per width.
- [Setup and dependency audit](environment/SETUP.md), [native lock](environment/requirements-lock.txt), [container packages](environment/image-packages.txt), [Slurm accounting](environment/pg-accounting.txt), [paper-to-code mapping](docs/REPRODUCTION_PLAN.md), [failed dependency resolution and setup logs](runs/setup/).
- [Run manifest](results/run_manifest.csv) identifies script, environment, command and log for each experiment. Git source is pinned at `1ea71b1142cc82d789687ae413bba1779230a4c2`. The amd64 OCI digest is `sha256:fea470a07c22783c357e3682fb5fdcf3293009c03da607622213316a4049d886`. The checkout excludes Dockerfile.local; the image includes it.

## Reproduction commands

Run from the course artifact root. The full instructions include exact warm-test and analysis commands and how to select new Slurm job IDs. [Reproducibility guide](docs/REPRODUCIBILITY.md)

```bash
bash scripts/setup.sh
scripts/run.sh LGBM runs/smoke_test/new --smoke --iterations 1
sbatch --wait slurm/standalone.sbatch
sbatch --wait slurm/rice.sbatch
sbatch --wait slurm/postgres.sbatch
scripts/run.sh LGBM runs/standalone/LGBM
scripts/run.sh XGB runs/standalone/XGB
sbatch --wait slurm/extension.sbatch
# Regenerate using the archived run IDs
uv run --no-project --python .venv/bin/python python scripts/analyze.py
bash scripts/build.sh
```

## Scope and remaining inputs

This is a partial reproduction of paper tables, covering three dataset/model pairs. Regression, Hits, MNIST, SQL-only baselines and the other table rows were outside the executed subset. The original sampler leaves warm-up and row pairing uncontrolled. The warm extension addresses both while changing the measurement boundary. The width study measures a single feature order and split. No independent replication across seeds or machines was performed.

The original workspace contained no prior course write-up. Junqi Qu and Haoyu Zheng jointly conducted the experiments, analyzed the results and wrote the report, contributing 50% each. The [course repository](https://github.com/AriaQJ/InferDB) is private. The shared copy uses placeholders for cluster accounts, internal node names and site-specific project paths in diagnostic logs. Measurement CSVs are preserved byte for byte.
