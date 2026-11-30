#!/bin/bash
set -eu
mkdir -p data/images runs/setup
export UV_CACHE_DIR="$PWD/data/uv-cache" APPTAINER_CACHEDIR="$PWD/data/images/cache" APPTAINER_TMPDIR="${TMPDIR:-/tmp}"
sha=1ea71b1142cc82d789687ae413bba1779230a4c2
if [ ! -d upstream/.git ]; then git clone https://github.com/hpides/inferdb upstream; git -C upstream checkout "$sha"; fi
test "$(git -C upstream rev-parse HEAD)" = "$sha"
if [ ! -f data/images/authors.sif ]; then apptainer pull data/images/authors.sif docker://hpides/inferdb@sha256:fea470a07c22783c357e3682fb5fdcf3293009c03da607622213316a4049d886; fi
apptainer exec --cleanenv -B "$PWD:$PWD" --pwd "$PWD" data/images/authors.sif unzip -o /app/inferdb/data/paper_data.zip 'paper_data/creditcard/c*' paper_data/rice/rice.csv -d data
if [ ! -e upstream/data/paper_data ]; then ln -s ../../data/paper_data upstream/data/paper_data; fi
if [ ! -x .venv/bin/python ]; then uv venv --python 3.11 .venv; fi
uv pip install --python .venv/bin/python -r environment/requirements-lock.txt
