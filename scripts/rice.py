import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'upstream/experiments/standalone'))
import rice
out=Path(sys.argv[1])
model=rice.xgb.XGBClassifier(objective="multi:softmax",num_class=5,random_state=42,n_jobs=-1)
x,xt,y,yt=rice.get_experiment_data()
exp=rice.Standalone(x,xt,y,yt,'rice','multi-class',False,False,pipeline=rice.get_pipeline(model))
for i in range(5):
    dest=out/f'rep{i}.csv'
    if dest.exists(): continue
    frame=exp.create_report(cat_mask=[])
    assert len(frame)==1 and frame.testing_instances.iloc[0]==len(yt)
    frame['iteration']=i
    frame.to_csv(dest,index=False)
