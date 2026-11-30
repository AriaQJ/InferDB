"""Execute the two upstream Fraud/XGB Table 3 paths in a private database."""
import sys
from pathlib import Path
import psycopg2
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'upstream/experiments/postgres/creditcard'))
import creditcard_pgml as f
import transpiler
out = Path(sys.argv[1])
# Use libpq's private Unix socket instead of the checkout's fixed host/port.
transpiler.connect = lambda section: psycopg2.connect("")
model = f.xgb.XGBClassifier(n_estimators=350, objective='binary:logistic',
                            random_state=42, n_jobs=-1, gamma=1, subsample=0.5, eta=0.05)
for method in ('pgml','inferdb'):
    if (out / (method+'.csv')).exists():
        continue
    x, xt, y, yt, names = f.get_experiment_data()
    cls = f.PGML if method == 'pgml' else f.InferDB
    exp = cls(x, xt, y, yt, 'creditcard', 'classification', False, False,
              pipeline=f.get_pipeline(model), feature_names=names)
    exp.create_aux_functions()
    exp.create_test_table()
    exp.insert_test_tuples()
    exp.create_train_table()
    exp.insert_train_tuples()
    if method == 'pgml':
        exp.translate_column_transfomer(source_table='test')
        frame = exp.create_report_pg("'xgboost'", """'{"n_estimators":350,"gamma":1,"subsample":0.5,"eta":0.05}'""", iterations=5)
    else:
        frame = exp.create_report_pg(iterations=5)
    assert len(frame)==5 and (frame['Batch Size (Records)']==len(yt)).all()
    assert (frame['End-to-End Latency (ms)']>0).all()
    frame.to_csv(out / (method+'.csv'), index=False)
