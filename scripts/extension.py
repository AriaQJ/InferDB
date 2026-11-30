"""Sweep key width with a fixed XGB teacher trained only on the training split."""
from pathlib import Path
import io, json, sys
from time import perf_counter_ns
import joblib, pandas as pd, numpy as np
from sklearn.metrics import f1_score
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'upstream/experiments/standalone'))
import credit_card_new_pipeline as f
from inference_trie import Trie
from optimizer import Problem
from encoder import Encoder
out=Path(sys.argv[1])
x,xt,y,yt=f.get_experiment_data()
model=f.get_pipeline(f.xgb.XGBClassifier(n_estimators=350,objective="binary:logistic",random_state=42,n_jobs=-1,gamma=1,subsample=0.5,eta=0.05))
pred=model.fit(x,y).predict(x)
enc=Encoder('classification')
enc.fit(x,pred,[])
encoded=enc.transform_dataset(x,list(range(x.shape[1])))
prob=Problem(encoded,pred,enc.num_bins,'classification',1)
prob.set_costs()
selected=json.loads(pd.read_csv(root/'runs/standalone/XGB/rep0.csv').selected_columns[0])
order=selected+[int(j) for j in np.argsort(prob.costs_array)[::-1] if j not in selected]
for k in (1,2,4,6,8):
    dest=out/f'width{k}.csv'
    if dest.exists(): continue
    cols=order[:k]
    df=pd.DataFrame(encoded[:,cols])
    df['target']=pred
    groups=df.groupby(list(range(k))).target.mean()
    trie=Trie('classification')
    keys=set()
    for key,avg in groups.items():
        key=(key,) if k==1 else key
        keys.add(key)
        trie.insert(key,round(avg))
    buf=io.BytesIO()
    joblib.dump(trie,buf)
    count=[0,0]
    query_ns=[0,0]
    total=0
    labels=[]
    for row in xt:
        start=perf_counter_ns()
        key=enc.transform_single(row[cols],cols)
        mid=perf_counter_ns()
        label=trie.query(key)
        end=perf_counter_ns()
        hit=int(tuple(key) in keys)
        query_ns[hit]+=end-mid
        count[hit]+=1
        total+=end-start
        labels.append(label)
    pd.DataFrame([dict(width=k,columns=str(cols),keys=len(keys),trie_bytes=buf.tell(),tests=len(xt),misses=count[0],mean_us=total/len(xt)/1000,hit_us=query_ns[1]/count[1]/1000,miss_us=query_ns[0]/count[0]/1000 if count[0] else None,macro_f1=f1_score(yt,labels,average='macro'))]).to_csv(dest,index=False)
