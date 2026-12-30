"""Recompute the distinct A/m intervention from stored model states and GP proxies."""
import json
from pathlib import Path
import pandas as pd
import numpy as np
from research.cloud_benchmark import PENALTY
from research.p1_replay import FAMILIES,H,event
from research.pass_inputs import BASE
from research.p2_claims import ROOT

CAL=ROOT/'cloud-cal-v1'

def run():
    ledger=pd.read_csv(CAL/'factor_trajectory.csv')
    rows=[]
    for panel in ('original','sync'):
        clouds={r['id']:r['cloud'] for r in json.loads((BASE/(panel+'.json')).read_text())}
        for h in H:
            with np.load(BASE/f'{panel}_{h}d.npz') as z:
                ids=z['ids']
                y=z['reference'][:,:3]
            assert len(set(ids))==len(ids)
            groups=np.array([clouds[k] for k in ids])
            table={}
            for g in FAMILIES:
                for tag,names in [('',('anchored','calibrated')),('factor_',('constant','external'))]:
                    with np.load(CAL/f'{tag}{panel}_{g}_{h}.npz') as z:
                        i=z['index']
                        assert np.array_equal(np.sort(i),np.flatnonzero([event(k)==g for k in groups]))
                        for m in names:
                            a=z[m]
                            err=table.setdefault(m,np.full(len(ids),np.nan))
                            err[i]=np.where(a[:,6].astype(bool),np.linalg.norm(a[:,:3]-y[i],axis=1),PENALTY)
            for cloud in ['all',*sorted(set(groups))]:
                k=groups==cloud if cloud!='all' else np.ones(len(ids),bool)
                d=ledger[(ledger.panel==panel)&(ledger.h==h)&(ledger.cloud==cloud)].set_index('model')
                for m,err in table.items():
                    np.testing.assert_allclose(np.quantile(err[k],[.5,.9]),d.loc[m,['median','p90']].astype(float),rtol=1e-11)
                for a,b in [('constant','anchored'),('external','calibrated'),('anchored','calibrated')]:
                    x=table[a][k]
                    z=table[b][k]
                    rows.append(dict(panel=panel,h=h,cloud=cloud,base=a,model=b,n=len(x),prior=np.median(x),
                        candidate=np.median(z),gain=1-np.median(z)/np.median(x),paired_win=(z<x).mean(),
                        paired_median=np.median(z-x),p90_change=np.percentile(z,90)-np.percentile(x,90)))
    results=pd.DataFrame(rows)
    results.to_csv(ROOT/'p2-claims-v1/area.csv',index=False,mode='x')
    print(results.query('h==180 and (cloud=="all" or (panel=="sync" and base=="constant"))').round(4).to_string(index=False))
if __name__=='__main__':run()
