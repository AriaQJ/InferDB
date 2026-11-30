# Reproducing the course artifact

Start in the project root on a CPU allocation. Dependencies, disk requirements and the private database layout are described in [SETUP.md](../environment/SETUP.md). Recreate the official Git checkout, image, data and native Python lock:

```bash
bash scripts/setup.sh
sha256sum data/paper_data/creditcard/creditcard.csv
scripts/run.sh LGBM runs/smoke_test/new --smoke --iterations 1
```

The expected Fraud checksum is `76274b691b16a6c49d3f159c883398e03ccd6d1ee12d9d8ee38f4b4b98551a89`. A successful smoke result has 20,000 training rows, 4,000 test rows, finite metrics and exit 0. Smoke scores are excluded from the paper comparison.

## Full experiments

Submit the jobs sequentially from the artifact root. Multifile upstream serialization uses fixed filenames; avoid running two jobs for the same model at once. Substitute the completed job IDs in the analysis step. On the archived run, the standalone and Rice scripts ran sequentially under screen inside an existing Slurm CPU allocation (50161399). The dedicated database job was 52354365. Two initially queued standalone jobs were cancelled while pending and replaced by the existing allocation.

```bash
sbatch --wait slurm/standalone.sbatch
sbatch --wait slurm/rice.sbatch
sbatch --wait slurm/postgres.sbatch
```

The standalone jobs use the authors' image. The wrapper selects two original Fraud configurations and one Rice configuration. Single-row measurements use the original unpaired ten-row sampler. No explicit warm-up is inserted into this protocol. All effectiveness metrics use the complete test split. Source files under upstream are unmodified. scripts/postgres.py redirects the connection factory to a private socket and creates the test table explicitly for each method. The PGML and InferDB report helpers, SQL translation, generated scoring functions and original hyperparameter strings are reused.

For the native-environment sensitivity, use the original output directories below on a fresh checkout. The width sweep reads the selected columns from the native XGB verification. Scripts checkpoint standalone reports one CSV per iteration. For independent reruns use a new allocation/run directory. A completed CSV should only be reused with identical inputs, code and environment.

```bash
scripts/run.sh LGBM runs/standalone/LGBM
scripts/run.sh XGB runs/standalone/XGB
sbatch --wait slurm/extension.sbatch
```

The warm extension runs in an existing Slurm allocation. Refit the model, warm both methods on 32 unseen rows, then time 128 paired inputs per block for five blocks. The seed is 2026, method order alternates, and individual row timings are preserved:

```bash
warm_dir="runs/warm/$SLURM_JOB_ID"
mkdir -p "$warm_dir"
/usr/bin/time -v apptainer exec --cleanenv -B "$PWD:$PWD" --pwd "$PWD" data/images/authors.sif python scripts/warm.py "$warm_dir" > "$warm_dir/log" 2>&1
echo "$?" > "$warm_dir/exit"
```

## Analysis and document build

To regenerate the tables and four PDF figures from the archived raw files:

```bash
uv run --no-project --python .venv/bin/python python scripts/analyze.py
bash scripts/build.sh
```

For a new run set `--standalone runs/container_fraud/<job>`, `--postgres runs/postgres/<job>`, `--rice runs/rice/<job>` and `--sparsity runs/sparsity/<job>` on analyze.py. Verify exit status and iteration IDs before interpreting results. The report and slide text describe the archived experiment; update numerical prose deliberately for new data. LaTeX figure links resolve relative to the report or presentation directory.

## Measurement dictionary

- Standalone CSV runtimes are seconds; multiply by 1,000 for milliseconds. End-to-end is the sum of average preprocessing and scoring at batch size one. Speedups use the ratio of method means on the same workload.
- A standalone macro score averages class scores with equal weight. Binary PostgreSQL precision, recall and F1 use the fraud-positive class. A zero sample SD across five reports reflects one fixed model and split.
- Standalone index_runtime covers encoding, selection, aggregation and insertion. training_runtime includes training_preprocessing_runtime. The authors' training-table sums overlap these timers. The comparison CSV retains that convention only for explicitly named table totals.
- Database stages use a server-side timer on already prepared relations. MB uses 1,000,000 bytes. PGML size is a local serialized pipeline proxy. InferDB size is pg_total_relation_size on the prediction relation.
- The sparsity study times one pass per width over all test inputs. Membership instrumentation falls outside both timing intervals. Conditional costs are blank when there were zero misses. A serialized trie excludes the encoder.
- Resource figures are scoped to their tools. Per-process peak RSS and GNU time output are in run files. PostgreSQL job-level Slurm accounting is in environment/pg-accounting.txt. The project has no independent storage-throughput benchmark.

## Sources and publication

[InferDB paper](https://doi.org/10.14778/3659437.3659441) · [pinned implementation](https://github.com/hpides/inferdb/tree/1ea71b1142cc82d789687ae413bba1779230a4c2) · [authors' data image](https://hub.docker.com/r/hpides/inferdb/tags) · [independent Fraud CSV provenance](https://www.tensorflow.org/tutorials/structured_data/imbalanced_data). The repository README links to the report, slides and per-run evidence.

