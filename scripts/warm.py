"""Paired warm sensitivity on Fraud/LGBM. Run inside the official image."""
import sys
from pathlib import Path
from time import perf_counter_ns
import numpy as np
import pandas as pd
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'upstream/experiments/standalone'))
import credit_card_new_pipeline as f

out = Path(sys.argv[1])
x, xt, y, yt = f.get_experiment_data()
model = f.LGBMClassifier(n_estimators=350, n_jobs=-1, objective='binary',
                         class_weight='balanced', reg_lambda=1, reg_alpha=1)
exp = f.Standalone(x, xt, y, yt, 'creditcard', 'classification', False, False,
                   pipeline=f.get_pipeline(model))
trie, _ = exp.create_standalone_index([])
def indexed(row):
    return trie.query(exp.encoder.transform_single(row[exp.solution], exp.solution))
def pipeline(row):
    return exp.pipeline.predict(row.reshape(1,-1))[0]
ids = np.random.default_rng(2026).permutation(len(xt))
for i in ids[:32]:
    pipeline(xt[i])
    indexed(xt[i])
for rep in range(5):
    records = []
    for pos,i in enumerate(ids[32+rep*128:32+(rep+1)*128]):
        row = xt[i]
        methods = (pipeline,indexed) if pos%2==0 else (indexed,pipeline)
        for method in methods:
            start = perf_counter_ns()
            prediction = method(row)
            elapsed = perf_counter_ns()-start
            records.append((rep,i,method.__name__,elapsed,int(prediction)))
    pd.DataFrame(records, columns=['rep','test_position','method','latency_ns','prediction']).to_csv(out/f'rep{rep}.csv',index=False)

