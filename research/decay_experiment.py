"""D2. Weight-frozen differential decay contrasts and matched-clock audit."""
import argparse
import json
from time import perf_counter
import numpy as np
import pandas as pd
import torch
from research.decay_audit import cohorts,metadata,labels,counts,archived,cache,FOLDS,H,ROOT,Path
from research.cloud_density import Atmosphere
from research.r3_score import restore
from research.decay_kernel import forecast

ARMS={'baseline':('projected',0),'factor':('projected',1),'instant':('projected',2),
      'oracle_rate':('realized',0),'oracle_factor':('realized',1),
      'flat':('flat',0),'fine':('projected',1),'baseline_fine':('projected',0)}


@torch.no_grad()
def prepare(c,ix,fold):
    x=[v[ix] for v in c.new]
    return frozen_parameters(x,c.dynamic.drv[c.loc[ix]*185],fold)


@torch.no_grad()
def frozen_parameters(x,drivers,fold):
    nets=restore(fold,'decay')
    z=torch.stack([torch.stack(net(*x)) for net in nets])
    area=z[:,0].log().mean(0).exp()
    tau,start=z[:,1:].mean(0)
    # Combine static weather driver terms into first-layer intercepts.
    f,avg,ap=drivers.T
    drv=torch.stack(((f-120)/70,(avg-120)/70,(ap.log1p()-2)/2),1)
    w=np.zeros((len(drivers),len(nets),11,3))
    for j,net in enumerate(nets):
        lin,_,head=net.density.net
        slope=lin.weight[:,0]/250
        w[:,j,:10,0]=slope.numpy()
        w[:,j,:10,1]=(drv@lin.weight[:,1:].T+lin.bias-500*slope).numpy()
        w[:,j,:10,2]=head.weight.numpy()
        w[:,j,10,0]=head.bias.item()
    return area.numpy(),tau.numpy(),start.numpy(),w


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    c=cache()
    rows=cohorts(c)
    meta=metadata(rows,c)
    observed=Atmosphere()
    ix0,frac=observed.index(rows)
    torch.testing.assert_close(frac,c.f)
    env={'projected':(c.loc.numpy()*185,c.dynamic.log.numpy()),
         'realized':(ix0.numpy(),observed.log.numpy()),
         'flat':(c.loc.numpy()*185,np.repeat(c.old.log.numpy(),185,axis=0))}
    assert np.array_equal(np.unique(observed.days[ix0.numpy()])[c.loc.numpy()],observed.days[ix0.numpy()])
    tables=[]
    tic=perf_counter()
    for fold in FOLDS:
        ix=np.flatnonzero(c.family==fold)
        params=prepare(c,ix,fold)
        def call(weather,mode,d,steps):
            j,log=env[weather]
            return forecast(c.s.numpy()[ix],d,steps,j[ix],c.f.numpy()[ix],log,
                            c.dynamic.cos.numpy(),*params,mode)
        for h in H:
            q=labels(meta,c,rows,h).iloc[ix].copy()
            q['area'],q['tau'],q['initial_drag']=params[:3]
            d=h+c.delta[ix]
            steps=2*(h+1)+int(fold=='cosmos1408' and h>30)
            q['decay']=archived(c,'decay',h)[ix]
            for name,(weather,mode) in ARMS.items():
                z=call(weather,mode,d,steps*(2 if 'fine' in name else 1))
                q[name]=np.isfinite(z[:,0])
                if name in ('baseline','factor','oracle_rate','oracle_factor','fine'):
                    q[name+'_hp']=z[:,1]
                    q[name+'_exit_d']=z[:,0]
                    q[name+'_axis']=z[:,3]
                if name=='baseline':q['initial_eq']=z[:,2]
            flips=int((q.baseline!=q.decay).sum())
            print(fold,h,'replay discrepancies',flips,'elapsed',round(perf_counter()-tic,2),flush=True)
            q.to_csv(out/f'{fold}_{h}.csv',index=False,mode='x')
            tables.append(q)
        if fold=='cosmos1408':
            # Same endpoint as original + 180, but from the later synchronized prefix.
            # Limit both forecasts to their supported horizon, preserve original labels.
            a=meta.iloc[ix]
            original=a[a.panel=='original'].set_index('id')
            target=a.id.map(original.issue).to_numpy()+180
            lead=target-a.issue.to_numpy()
            take=(a.panel.to_numpy()=='sync')&(lead>0)&(lead<=180)
            d=np.where(take,lead,180.)+c.delta[ix]
            view=a[take].copy()
            view['lead']=lead[take]
            for name in ['baseline','factor','oracle_rate','oracle_factor']:
                z=call(*ARMS[name],d,726)
                view[name]=np.isfinite(z[take,0])
            view.to_csv(out/'same_endpoint.csv',index=False,mode='x')
    full=pd.concat(tables,ignore_index=True)
    summary=[]
    for (p,g,h),q in full.groupby(['panel','cloud','h']):
        for method in ARMS:
            summary.append(dict(panel=p,cloud=g,h=h,model=method,**counts(q,method)))
    pd.DataFrame(summary).to_csv(out/'counts.csv',index=False,mode='x')
    assert not (full.decay!=full.baseline).any(), 'Reconcile archived boundaries first'


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    run(cli.parse_args().out)
