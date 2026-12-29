"""Independent prefix replay of experimental historical-weather trajectories and survival."""
import argparse,json
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from research.common_grid import ROOT,SPAN,MEMBERS,H,daily,paths,average,thresholds,read
from research.drag_rates import prefix_parameters,event
from research.decay_watch import History
from research.survival_model import exit_probability
from research.geometry_drag import integrate,readout
from research.decay_audit import BASE
from research.common_weather import support
from research.cloud_atmosphere import weather


@torch.no_grad()
def forecast(rows,lead,library,calibration):
    """Point estimates at requested leads and separate survival at 30/90/180 days.
    Do not pool scenarios across different origin days as a common draw.
    """
    s,z=prefix_parameters(rows,ROOT/'drag-rates-v3')
    times=np.broadcast_to(np.asarray(lead,float),(len(rows),))
    if not np.all((times>0)&(times<=181)):raise ValueError('Unsupported forecast lead')
    hist=History(rows)
    j,f=hist.index(rows)
    frac=f.numpy()
    cos=hist.cos.numpy()
    prior=daily(s.numpy(),j.numpy()-7,hist.log.numpy(),cos,7).mean(1)
    origin=hist.days[j.numpy()]
    with np.load(Path(library)/'library.npz') as lib:
        unique,loc,starts=paths(origin,lib)
        flags=support(unique,lib,weather()[0])[loc]
        log=lib['log']
    avg=average(log,starts)
    delta=np.array([(r['issue']-r['times'][-1])/86400 for r in rows])
    t=times+delta
    y=integrate(s.numpy(),z.numpy(),t[:,None],frac,loc*SPAN,avg,cos,prior,weather=True)
    _,p,v,ok=readout(s,t,y[:,0])
    params=json.loads((Path(calibration)/'calibration.json').read_text())
    sigma=np.empty(len(rows))
    families=np.array([event(r['cloud']) for r in rows])
    for family in np.unique(families):
        k=np.flatnonzero(families==family)
        fit=params[family]
        if not set(fit['train_ids']).isdisjoint(rows[i]['id'] for i in k):
            raise ValueError('Overlapping training rows')
        sigma[k]=fit['sigma']
    result=np.empty((len(rows),3,MEMBERS))
    for m in range(MEMBERS):
        selected=log[(starts[:,m,None]+np.arange(SPAN)).ravel()]
        cut=thresholds(s.numpy(),z.numpy(),delta[:,None]+np.array(H),frac,loc*SPAN,selected,cos,prior=prior)
        for sd in np.unique(sigma):
            k=sigma==sd
            result[k,:,m]=1-exit_probability(cut[k],0.,sd)
    return dict(teme_km=p.numpy(),velocity_kms=v.numpy(),valid=ok.numpy(),horizons=tuple(H),
                survival=result.mean(2),conditional=result,origin_days=origin,
                outside_historical_range=flags.any(1),outside_flux81=flags[:,2])


def run(library,calibration,point,out):
    torch.set_num_threads(1)
    out.mkdir(parents=True,exist_ok=False)
    scores=read(point/'positions.csv')
    survival=read(calibration/'probabilities.csv')
    checks=[]
    for panel in ['original','sync']:
        raw=json.loads((BASE/f'{panel}.json').read_text())
        rows=[{k:r[k] for k in ['id','cloud','issue','times','history']} for r in raw]
        keys=[r['id'] for r in rows]
        lead=np.full(len(rows),180.)
        with np.load(BASE/f'{panel}_180d.npz') as b:
            loc=pd.Index(keys).get_indexer(b['ids'])
            assert np.all(loc>=0)
            lead[loc]=(b['times']-np.array([rows[i]['issue'] for i in loc]))/86400
            y=forecast(rows,lead,library,calibration)
            err=np.where(y['valid'][loc],np.linalg.norm(y['teme_km'][loc]-b['reference'][:,:3],axis=1),20000.)
        ref=scores[(scores.panel==panel)&(scores.h==180)]
        assert np.array_equal(ref.id,np.array(keys)[loc])
        np.testing.assert_allclose(err,ref.analog,atol=.001,rtol=0)
        prob=survival[survival.panel==panel].pivot(index='id',columns='h',values='joint_survival').loc[keys,list(H)]
        np.testing.assert_allclose(y['survival'],prob,atol=1e-12,rtol=0)
        checks.append(dict(panel=panel,positions=len(loc),survival=prob.size,
                           outside=int(y['outside_historical_range'].sum()),km=max(abs(err-ref.analog)),
                           probability=np.max(abs(y['survival']-prob.to_numpy()))))
        print(checks[-1],flush=True)
    pd.DataFrame(checks).to_csv(out/'checks.csv',mode='x',index=False)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for k in ['library','calibration','point','out']:cli.add_argument('--'+k,type=Path,required=True)
    run(**vars(cli.parse_args()))
