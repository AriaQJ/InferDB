"""Regenerate tables and vector figures from the completed runs."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from shutil import copyfile

p=argparse.ArgumentParser()
p.add_argument('--standalone',default='runs/container_fraud/50161399')
p.add_argument('--postgres',default='runs/postgres/52354365')
p.add_argument('--sparsity',default='runs/sparsity/50161399')
p.add_argument('--rice',default='runs/rice/50161399')
a=p.parse_args()
out=Path('results')
def reps(path):
    files=sorted(path.glob('rep*.csv'))
    assert len(files)==5 and (path/'exit').read_text().strip()=='0', path
    d=pd.concat([pd.read_csv(f).assign(source=str(f)) for f in files],ignore_index=True)
    assert sorted(d.iteration)==list(range(5))
    return d
fraud={m:reps(Path(a.standalone)/m) for m in ('LGBM','XGB')}
rice=reps(Path(a.rice))
sets={('Fraud',m):d for m,d in fraud.items()}
sets['Rice','XGB']=rice
pg={m:pd.read_csv(Path(a.postgres)/(m+'.csv')) for m in ('pgml','inferdb')}
assert (Path(a.postgres)/'exit').read_text().strip()=='0'
assert all(len(d)==5 and (d['Batch Size (Records)']==85443).all() for d in pg.values())
s=pd.concat([pd.read_csv(f) for f in Path(a.sparsity).glob('width*.csv')]).sort_values('width')
assert list(s.width)==[1,2,4,6,8]
s.to_csv(out/'sparsity.csv',index=False)
rows=[]
def compare(dataset,model,metric,paper,series,digits,table):
    mean=series.mean()
    rows.append(dict(table=table,dataset=dataset,model=model,metric=metric,paper=paper,mean=mean,sd=series.std(),difference=mean-paper,relative_pct=100*(mean/paper-1),status='REPRODUCED' if round(mean,digits)==paper else 'PARTIALLY REPRODUCED'))
for (dataset,m),d in sets.items():
    for side,original in [('model',(.94,.93,.94) if m=='LGBM' else (.94,.91,.98)),('index',(.90,.90,.90))]:
        if dataset=='Rice': original=(.99,)*3 if side=='model' else (.94,)*3
        for name,v in zip(('f1','recall','precision'),original):
            compare(dataset,m,side+' macro '+name,v,d[side+'_'+name],2,2)
d=fraud['LGBM']
for label,v,series,digits in [
 ('ML inference ms',50,1000*d.model_end_to_end_runtime,0),('InferDB inference ms',.02,1000*d.index_end_to_end_runtime,2),
 ('preprocessing s',.3,d.training_preprocessing_runtime,1),('learning field s',7,d.training_runtime,0),('ML table total s',7,d.training_runtime+d.training_preprocessing_runtime,1),
 ('embedding transform s',.6,d.encoding_runtime,1),('selection s',4.3,d.solution_runtime,1),('population field s',17,d.index_runtime,0),('index table total s',22,d.index_runtime+d.encoding_runtime+d.solution_runtime,0)]:
    compare('Fraud','LGBM',label,v,series,digits,1)
for m,vs in [('pgml',(70,4000,4000,.61)),('inferdb',(65,42,108,.21))]:
    d=pg[m]
    for name,v,col,digits in zip(('encode ms','score ms','total ms','size MB'),vs,('Encode Scale Latency (ms)','Score Latency (ms)','End-to-End Latency (ms)','Size (B)'),(0,0,0,2)):
        compare('Fraud','XGB',m+' '+name,v,d[col]/(1e6 if col=='Size (B)' else 1),digits,3)
c=pd.DataFrame(rows).sort_values(['table','dataset','model'])
c.to_csv(out/'comparison.csv',index=False)
(out/'PAPER_COMPARISON.md').write_text('# Paper comparison\n\nMeans and sample SD across five reports. A fit is reused within each standalone run. Repeated training fields describe one fit. The source values are printed means from [Tables 1–3](https://doi.org/10.14778/3659437.3659441). Differences are observed minus published. REPRODUCED marks agreement at the displayed decimal precision; PARTIALLY REPRODUCED marks an executed comparable row whose value differs. This is a descriptive rule. The published 4k latency is approximate. The upstream training-table sums overlap.\n\n'+c.to_markdown(index=False,floatfmt='.4f')+'\n\nOther model/dataset pairs in Tables 1–3: NOT ATTEMPTED. Native Fraud repeats and the width sweep are separate analyses. Different processors, package versions for the native runs, cold first passes, ten unpaired latency samples, and separate PGML training limit attribution.\n')
pd.concat([d.assign(dataset=k[0],teacher=k[1]) for k,d in sets.items()]).to_csv(out/'standalone.csv',index=False)
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
blue,green='#264e73','#00816d'
def save(fig,name):
    fig.tight_layout()
    path=out/'figures'/(name+'.pdf')
    fig.savefig(path,bbox_inches='tight')
    if Path('report/figures').is_dir():
        copyfile(path,Path('report/figures')/path.name)
    plt.close(fig)
fig,ax=plt.subplots(figsize=(7,3.0))
for m,color in [('LGBM',blue),('XGB',green)]:
    d=fraud[m]
    for side,style in [('model','o-'),('index','s--')]:
        ax.plot(d.iteration+1,d[side+'_end_to_end_runtime']*1000,style,color=color,label=m+' '+('pipeline' if side=='model' else 'index'))
ax.set(yscale='log',xlabel='Report iteration (ten single-row requests per method)',ylabel='Mean latency (ms)',xticks=range(1,6))
ax.legend(ncol=2,fontsize=9)
save(fig,'latency')
fig,ax=plt.subplots(figsize=(7,2.8))
for i,((ds,m),d) in enumerate(sets.items()):
    for j,side in enumerate(('model','index')):
        val=d[side+'_f1'].mean()
        ax.barh(i+(j-.5)*.32,val,.31,color=[blue,green][j],label=['Pipeline','InferDB'][j] if i==0 else None)
        ax.text(val-.015,i+(j-.5)*.32,f'{val:.3f}',va='center',ha='right',color='white',weight='bold')
ax.set(yticks=range(3),yticklabels=[f'{ds} / {m}' for ds,m in sets],xlabel='Held-out macro F1',xlim=(0,1))
ax.legend(loc='lower left',bbox_to_anchor=(0,1),ncol=2)
save(fig,'accuracy')
fig,ax=plt.subplots(figsize=(7,2.8))
for j,(m,vals) in enumerate([('Published',[4000,108]),('Reproduced',[pg[t]['End-to-End Latency (ms)'].mean() for t in ('pgml','inferdb')])]):
    bars=ax.bar(np.arange(2)+(j-.5)*.33,vals,.32,color=[blue,green][j],label=m)
    ax.bar_label(bars,fmt='%.0f')
ax.set(yscale='log',ylabel='Batch latency (ms)',xticks=[0,1],xticklabels=['PGML / XGB','InferDB'],ylim=(30,9000))
ax.legend(ncol=2)
save(fig,'database')
fig,axes=plt.subplots(1,3,figsize=(9,2.8))
for ax,col,label in zip(axes,[s['keys'],100*s.misses/s.tests,s.macro_f1],['Occupied keys','Test misses (%)','Macro F1']):
    ax.plot(s.width,col,'o-',color=green)
    ax.set(xlabel='Features in key',ylabel=label,xticks=[1,2,4,6,8])
axes[0].set_yscale('log')
save(fig,'width')
print(c.to_string(index=False))
for key,d in sets.items():
    print(key,d[['model_end_to_end_runtime','index_end_to_end_runtime','index_runtime','model_f1','index_f1']].agg(['mean','std']).to_string())
