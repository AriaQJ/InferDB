# InferDB reproduction

Graduate database systems project reproducing selected results from *InferDB: In-Database Machine Learning Inference Using Indexes* (PVLDB 2024). We tested Fraud and Rice with the authors' implementation on HiPerGator and measured how increasing index width changes prediction quality and lookup cost.

**Course deliverables:** [Report (7 pages)](report/main.pdf) · [Presentation (11 slides)](presentation/slides.pdf) · [Speaker notes and Q&A](presentation/SPEAKER_NOTES.md) · [Reproduction commands](docs/REPRODUCIBILITY.md)

## Results

| Experiment | Measured result |
|---|---|
| Table 1, standalone Fraud/LightGBM | The authors' single-row protocol averaged 54.19 ms for the pipeline and 0.02325 ms for InferDB. In a separate paired test after warm-up, the means were 12.64 and 0.0586 ms. |
| Table 2, predictive quality | Pipeline → index macro F1 was 0.9386 → 0.8984 on Fraud/LightGBM, 0.9426 → 0.9043 on Fraud/XGBoost, and 0.9992 → 0.9354 on Rice/XGBoost. |
| Table 3, PostgreSQL Fraud/XGBoost | For 85,443 held-out transactions, PGML averaged 2,337 ms per batch and InferDB 70.1 ms, a 33.3× speedup. Both detected 110 frauds. False alarms increased from 6 to 27. |
| Extension, index sparsity | Increasing the Fraud key from four to eight features raised misses from 48 to 22,285 on the same test set. Mean embedding-plus-lookup time rose from 18.5 to 37.2 µs. |

Five standalone reports reused each fitted teacher. The first ten pipeline calls had a large effect on the mean. The PostgreSQL result times two server-side stages over prepared relations. These timings describe different workloads. [Paper comparison](results/PAPER_COMPARISON.md) · [Run manifest](results/run_manifest.csv)

## Review or reproduce

The PDFs, [comparison CSV](results/comparison.csv), [per-run measurements](runs/) and [vector figures](results/figures/) can be reviewed directly on GitHub. To regenerate the tables and figures from the archived measurements on a machine with Python 3.11 and uv, run the following from the repository root:

```bash
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python -r environment/requirements-lock.txt
uv run --no-project --python .venv/bin/python python scripts/analyze.py
```

To rerun training and database benchmarks, follow the [environment setup](environment/SETUP.md) and [experiment guide](docs/REPRODUCIBILITY.md). The setup script retrieves the pinned upstream revision, container image and datasets. The [LaTeX report](report/main.tex) and [Beamer deck](presentation/slides.tex) are editable. The build script uses the HiPerGator TeX Live module.

## Attribution and scope

Ricardo Salazar-Díaz, Boris Glavic and Tilmann Rabl developed InferDB. This repository contributes the reproduction harness, independent measurements, analysis and course materials. The experiment scripts import the authors' implementation from a separately retrieved checkout. The archive covers three dataset/model pairs and one PostgreSQL comparison. [Original paper](https://doi.org/10.14778/3659437.3659441) · [Pinned upstream source](https://github.com/hpides/inferdb/tree/1ea71b1142cc82d789687ae413bba1779230a4c2) · [Artifact handoff](FINAL_HANDOFF.md)
