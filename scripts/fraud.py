"""One paper configuration per invocation. Checkpoint each completed report."""
import argparse
import json
import os
import resource
import sys
import time
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "upstream/experiments/standalone"))
import credit_card_new_pipeline as fraud
import numpy as np
from sklearn.model_selection import train_test_split

p = argparse.ArgumentParser()
p.add_argument("model", choices=["LGBM", "XGB"])
p.add_argument("out", type=Path)
p.add_argument("--smoke", action="store_true")
p.add_argument("--iterations", type=int, default=5)
args = p.parse_args()
args.out.mkdir(parents=True, exist_ok=True)
x, xt, y, yt = fraud.get_experiment_data()
if args.smoke:
    x, _, y, _ = train_test_split(x, y, train_size=20000, stratify=y, random_state=42)
    xt, _, yt, _ = train_test_split(xt, yt, train_size=4000, stratify=yt, random_state=42)
model = (fraud.LGBMClassifier(n_estimators=350, n_jobs=-1, objective='binary',
          class_weight='balanced', reg_lambda=1, reg_alpha=1) if args.model == 'LGBM'
         else fraud.xgb.XGBClassifier(n_estimators=350, objective='binary:logistic',
          random_state=42, n_jobs=-1, gamma=1, subsample=0.5, eta=0.05))
exp = fraud.Standalone(x, xt, y, yt, "creditcard", "classification", False,
                       False, pipeline=fraud.get_pipeline(model))
for i in range(args.iterations):
    dest = args.out / f"rep{i}.csv"
    if dest.exists():
        continue
    result = exp.create_report(cat_mask=[])
    assert len(result) == 1 and np.isfinite(result.select_dtypes('number')).all().all()
    assert 0 < result.index_f1.iloc[0] <= 1 and result.testing_instances.iloc[0] == len(yt)
    result["selected_columns"] = json.dumps(list(map(int, exp.solution)))
    result["iteration"] = i
    result["train_positive"] = int(y.sum())
    result["test_positive"] = int(yt.sum())
    result["process_maxrss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    result.to_csv(dest.with_suffix(".tmp"), index=False)
    dest.with_suffix(".tmp").replace(dest)
