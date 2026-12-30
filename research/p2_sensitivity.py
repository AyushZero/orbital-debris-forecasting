"""Locked contrasts under alternate references and phase sampling. No model selection."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from research.p1_score import ROOT,REF,OUT,H,FAMILIES,MODELS,read,take,counts
from research.exposure_score import MAIN
from research.pass_inputs import ROOT as PASS,DAY
from research.p1_replay import event,sgp,probes
from research.exposure_replay import save

AUDIT=ROOT.parent/'p2-sensitivity-v1'

def partition(shift):
    if shift not in range(4):raise ValueError('Invalid phase shift')
    return np.arange(48)*4+(np.arange(48)+shift)%4

def run(out=AUDIT):
    out.mkdir(exist_ok=False)
    rows=[];distances=[]; phase=[]
    for h in H:
        raw=json.loads((PASS/f'{h}.json').read_text())
        for g in FAMILIES:
            cell=f'{g}_{h}'
            later=[r for r in raw if r['confirmed'] and r['later'] and event(r['prefix']['cloud'])==g]
            ids=np.array([r['prefix']['id'] for r in later])
            centers={r['center'] for r in later}
            assert len(centers)==1
            t=np.arange(-3240.,3240.1,15)
            center=centers.pop()
            from sgp4.api import Satrec
            from sgp4.conveniences import sat_epoch_datetime
            for r in later:
                epoch=sat_epoch_datetime(Satrec.twoline2rv(*r['later'])).timestamp()
                assert DAY/4<epoch-center<=DAY and r['later'][0][2:7]==r['prefix']['id']
            save(out,cell,ids,t,sgp([r['later'] for r in later],t+center),probes(),512)
            second=read(out,cell)
            b=read(REF/cell,'all')
            offset=json.loads((REF/cell/'offset.json').read_text())
            q={m:read(ROOT/cell,m) for m in MODELS}
            common=set.intersection(*(set(a['ids']) for a in q.values()))
            primary=sorted(k for k in b['ids'] if k in common and abs(offset[k])<=.25)
            repeat=sorted(set(primary)&set(second['ids']))
            for panel,keys,ref in [('primary',primary,b),('repeat',repeat,b),('later',repeat,second)]:
                y=ref['fixed'][:,take(ref,keys),1].sum(1)
                predictions={}
                for m,a in q.items():
                    for kind in ('mixed','fixed'):
                        x=a[kind][:,take(a,keys),1]
                        z=x.sum(1)
                        predictions[m,kind]=z
                        for shift in (-1,0,1,2,3):
                            ix=slice(None) if shift<0 else partition(shift)
                            rows.append(dict(h=h,family=g,panel=panel,n=len(keys),model=m,kind=kind,shift=shift,
                                mae=abs(z[ix]-y[ix]).mean(),rmse=np.sqrt(np.mean((z[ix]-y[ix])**2))))
                if panel=='primary':
                    for m in MODELS[:-1]:
                        for kind in ('fixed','mixed'):
                            delta=predictions[m,kind]-predictions['shared',kind]
                            distances.append(dict(h=h,family=g,model=m,kind=kind,difference=abs(delta).mean()))
                    for m,a in q.items():
                        # Circular concentration relative to the near-epoch GP proxy, not true phase.
                        from research.exposure_score import phase as argument
                        delta=argument(a['state'][take(a,keys)])-argument(ref['state'][take(ref,keys)])
                        phase.append(dict(h=h,family=g,model=m,n=len(keys),cosine=np.cos(delta).mean(),
                            resultant=abs(np.exp(1j*delta).mean())))
    d=pd.DataFrame(rows)
    scores=pd.read_csv(OUT/'scores.csv')
    orig=scores.query('panel=="matched" and width==.25 and radius==150')
    rebuilt=d.query('panel=="primary" and shift==-1').copy()
    rebuilt['name']=rebuilt.model+'_'+rebuilt.kind
    cols=['family','h','name']
    assert len(rebuilt)==len(orig)==90
    np.testing.assert_allclose(orig.sort_values(cols).mae.to_numpy(),rebuilt.sort_values(cols).mae.to_numpy(),atol=1e-12)
    for name,df in [('sensitivity',d),('difference',pd.DataFrame(distances)),('phase',pd.DataFrame(phase))]:
        df.to_csv(out/(name+'.csv'),index=False)
    print(d.query('h>30 and kind=="mixed"').groupby(['panel','shift','model']).mae.mean().unstack().round(7))
    print(d.query('h>30 and shift==-1 and model=="shared"').groupby(['panel','kind']).mae.mean())
    print(pd.DataFrame(distances).query('h>30').groupby(['model','kind']).difference.mean())
if __name__=='__main__':run()
