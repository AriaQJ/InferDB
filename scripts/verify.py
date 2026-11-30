"""Verify the archived course run and record provenance for each configuration."""
import hashlib
import subprocess
from pathlib import Path
import pandas as pd
import numpy as np
import pymupdf

root = Path(__file__).resolve().parents[1]
source = subprocess.check_output(['git','-C',str(root/'upstream'),'rev-parse','HEAD'],text=True).strip()
assert source == '1ea71b1142cc82d789687ae413bba1779230a4c2'
native = 'environment/requirements-lock.txt'
image = 'amd64 sha256:fea470a07c22783c357e3682fb5fdcf3293009c03da607622213316a4049d886'
records = []
def register(folder, dataset, model, env, script, command, pattern):
    base = root/folder
    status = [*base.glob('*.exit'),*base.glob('exit')]
    logs = [*base.glob('*.log'),*base.glob('log')]
    files = sorted(base.glob(pattern))
    assert files and status and all(f.read_text().strip()=='0' for f in status)
    log = next((f for f in logs if f.name=='driver.log'), logs[0])
    script_hash = hashlib.sha256((root/script).read_bytes()).hexdigest()
    for f in files:
        d = pd.read_csv(f)
        assert len(d) > 0
        records.append(dict(dataset=dataset, model=model, configuration=folder, result=str(f.relative_to(root)), rows=len(d), upstream=source, environment=env, code=script, script_sha256=script_hash, command=command, log=str(log.relative_to(root)), exit=0))
register('runs/smoke_test/lgbm','Fraud smoke only','LGBM',native,'scripts/fraud.py','scripts/run.sh LGBM runs/smoke_test/lgbm --smoke --iterations 1','rep*.csv')
for model in ['LGBM','XGB']:
    register('runs/standalone/'+model,'Fraud',model,native,'scripts/fraud.py','scripts/run.sh '+model+' runs/standalone/'+model,'rep*.csv')
    register('runs/container_fraud/50161399/'+model,'Fraud',model,image,'scripts/fraud.py','bash slurm/standalone.sbatch','rep*.csv')
register('runs/rice/50161399','Rice','XGB',image,'scripts/rice.py','bash slurm/rice.sbatch','rep*.csv')
register('runs/postgres/52354365','Fraud','XGB',image,'scripts/postgres.py','sbatch slurm/postgres.sbatch','*.csv')
register('runs/sparsity/50161399','Fraud','XGB',native,'scripts/extension.py','bash slurm/extension.sbatch','width*.csv')
register('runs/warm/50161399','Fraud','LGBM',image,'scripts/warm.py','apptainer exec --cleanenv -B "$PWD:$PWD" --pwd "$PWD" data/images/authors.sif python scripts/warm.py runs/warm/50161399','rep*.csv')
pd.DataFrame(records).to_csv(root/'results/run_manifest.csv',index=False)

d = pd.read_csv(root/'results/standalone.csv')
assert len(d) == 15
assert (d.loc[d.dataset=='Rice','testing_instances']==7500).all()
assert (d.loc[d.dataset=='Fraud','testing_instances']==85443).all()
for side in ['index','model']:
    assert np.allclose(d[side+'_end_to_end_runtime'],d[side+'_avg_scoring_runtime']+d[side+'_avg_preprocessing_runtime'])
    assert d[side+'_f1'].between(0,1).all()
warm = pd.concat([pd.read_csv(f) for f in sorted((root/'runs/warm/50161399').glob('rep*.csv'))])
paired = warm.pivot(index=['rep','test_position'],columns='method',values='latency_ns')
assert len(paired)==640 and paired.notna().all().all() and (paired>0).all().all()
warm_mean = paired.groupby('rep').mean()/1e6
warm_mean.to_csv(root/'results/warm_blocks_ms.csv')
print('Warm mean ms',warm_mean.mean().to_dict(),'ratio',warm_mean.pipeline.mean()/warm_mean.indexed.mean())
for f in ['report/main.pdf','presentation/slides.pdf']:
    with pymupdf.open(root/f) as doc:
        print(f,len(doc),'pages')
        assert all(len(page.get_text())>50 for page in doc)
        assert (5<=len(doc)<=10) if f.startswith('report') else len(doc)==11
print(len(records),'verified result files')

