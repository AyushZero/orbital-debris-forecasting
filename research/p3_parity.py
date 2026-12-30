"""P3 simulator parity with development replay. No sealed inputs."""
import json,time
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from orbital_lab.engine import PARENTS,PORTABLE,event,EVIDENCE
from orbital_lab.exposure import analysis,HORIZONS
from research.p1_replay import ROOT,MODELS

def run():
    if PORTABLE:raise ValueError('P1 replay and synchronized development histories required')
    torch.set_num_threads(1)
    base=Path('results')
    a=pd.read_csv(base/'observed-breakup-v3/metrics.csv').query('run==0 and panel=="early" and model=="transfer"')
    assert EVIDENCE['transfer']==a.groupby('family').scale.first().to_dict()
    assert EVIDENCE['mae']==pd.read_csv(base/'p2-sensitivity-v1/primary.csv').set_index('name').mae.to_dict()
    table=pd.read_csv(base/'common-survival-v1/probabilities.csv',dtype={'id':str}).query('panel=="sync"')
    rows=[]
    for parent in PARENTS:
        start=time.monotonic()
        encoded=analysis(dict(parent=parent,seed=7,count=96))
        elapsed=time.monotonic()-start
        d=json.loads(encoded)
        assert not d['artificial']
        for h in HORIZONS:
            q=d['horizons'][str(h)]
            selected=table[(table.h==h)&(table.cloud==parent)].set_index('id').loc[d['ids']]
            np.testing.assert_allclose(q['survival'],1-selected.centered)
            np.testing.assert_allclose(np.mean(q['remaining_paths']),selected.joint_survival.sum())
            for m in MODELS:
                b=q['models'][m]
                with np.load(ROOT/f'{event(parent)}_{h}'/(m+'.npz')) as z:
                    valid=pd.Index(z['ids'][z['ok']])
                    assert set(b['excluded'])==set(d['ids'])-set(valid)
                    residual=0.
                    for group,keys in [('common',q['common_ids']),('supported',[k for k in d['ids'] if k in valid])]:
                        if not keys:
                            assert b[group] is None
                            continue
                        prob=1-selected.loc[keys,'centered'].to_numpy()
                        for kind in ('fixed','mixed'):
                            f=z[kind][:,valid.get_indexer(keys)]
                            for suffix,v in [('',f.sum(1)),('_survival',np.einsum('por,o->pr',f,prob))]:
                                residual=max(residual,abs(v-b[group][kind+suffix]).max())
                    if residual>1e-9:raise ArithmeticError((parent,h,m,residual))
                    rows.append(dict(parent=parent,h=h,model=m,valid=b['valid'],common=q['common'],
                                     maximum=residual,seconds=elapsed,bytes=len(encoded)))
        print(parent,elapsed,len(encoded),flush=True)
    df=pd.DataFrame(rows)
    print('comparisons',len(df),'maximum error',df.maximum.max())
    df.to_csv(base/'p3-parity-v1.csv',mode='x',index=False)
if __name__=='__main__':run()
