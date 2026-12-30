"""Robustness and independent recomputation of development catalogue transfer."""
import json
import numpy as np
import pandas as pd
from research.observed_inputs import ROOT,DAY,event
from research.observed_members import OUT,H,FAMILIES,read,counts,RADII,take

def transfer(group,history,outcomes):
    others=set(history)-{group}
    if set(history)!=set(FAMILIES) or any(v<=0 for v in history.values()):
        raise ValueError('Need three populated event groups')
    return history[group]*np.mean([outcomes[k]/history[k] for k in sorted(others)])

def run():
    samples=json.loads((ROOT/'sample.json').read_text())
    probes=pd.read_csv(OUT/'probes-v2.csv')
    original=pd.read_csv(OUT/'arrivals_scores.csv')
    rows=[]; inputs=[]
    for h in H:
        cells={}
        for g in FAMILIES:
            path=OUT/f'{g}_{h}'
            b=read(path,'all')
            age={k:(v['pairs']['first'][0]-v['start'])/DAY for k,v in samples.items() if event(v['cloud'])==g}
            offset=np.array([abs((samples[k]['pairs'][str(120+h)][0]-samples[k]['start'])/DAY-120-h) for k in b['ids']])
            with np.load(path/'forecast.npz') as f:
                times=np.array([age[k] for k in f['ids']])
                assert np.all(times<=120)
                for span in (15,30,45):
                    n=sum(120-span<v<=120 for v in age.values())
                    mask=times>120-span
                    if not mask.any():raise ValueError('Empty recent GP support')
                    unit=f['mixed'][:,mask].mean(1)
                    for width in (1,3):
                        ref=offset<=width
                        late=ref&np.array([age[k]>120 for k in b['ids']])
                        cells[g,span,width]=(n,late.sum(),unit,b['fixed'][:,late].sum(1),counts(b['fixed'][:,ref]))
                        inputs.append(dict(family=g,h=h,width=width,span=span,recent=n,valid=mask.sum(),late=late.sum()))
        for span in (15,30,45):
            for width in (1,3):
                history={g:cells[g,span,width][0] for g in FAMILIES}
                outcomes={g:cells[g,span,width][1] for g in FAMILIES}
                for g in FAMILIES:
                    n,actual,unit,arrivals,y=cells[g,span,width]
                    estimate=transfer(g,history,outcomes)
                    for (model,mode),f in probes[(probes.family==g)&(probes.h==h)].groupby(['model','mode']):
                        x=f.pivot(index='probe',columns='radius',values='extended').values
                        assert x.shape==y.shape==(192,3)
                        for method,size in [('none',0),('linear',n*h/span),('transfer',estimate),('oracle_count',actual)]:
                            change=size*unit
                            err=x+change-y
                            direct=change-arrivals
                            base=x-(y-arrivals)
                            np.testing.assert_allclose(base+direct,err,atol=1e-12)
                            for j,r in enumerate(RADII):
                                rows.append(dict(family=g,h=h,width=width,span=span,model=model,mode=mode,method=method,
                                  radius=r,actual=actual,size=size,mae=abs(err[:,j]).mean(),bias=err[:,j].mean(),
                                  arrival_mae=abs(direct[:,j]).mean(),arrival_bias=direct[:,j].mean(),
                                  existing_bias=base[:,j].mean(),rmse=np.sqrt(np.mean(err[:,j]**2))))
    df=pd.DataFrame(rows)
    keys=['model','family','h','radius','method']
    sub=df.query('width==3 and span==30 and ((model=="shared" and mode=="centered") or (model=="sgp4" and mode=="plain"))')
    v=original.merge(sub,on=keys,validate='one_to_one')
    assert len(v)==len(original)==216 and len(df)==5832
    for name in ('mae','arrival_mae','bias','rmse'):
        np.testing.assert_allclose(v[name+'_x'],v[name+'_y'],atol=1e-10)
    assert np.isfinite(df.select_dtypes('number')).all().all()
    pd.DataFrame(inputs).to_csv(OUT/'arrival_inputs.csv',index=False,mode='x')
    df.to_csv(OUT/'arrival_audit.csv',index=False,mode='x')
    print(df.query('radius==150 and model=="shared" and mode=="centered"').groupby(['width','span','method']).mae.mean().unstack())
    print(df.query('radius==150 and width==3 and span==30').groupby(['model','mode','method']).mae.mean().unstack())
if __name__=='__main__':run()
