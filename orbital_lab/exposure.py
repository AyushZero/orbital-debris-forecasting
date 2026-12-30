"""P1 orbit-mean occupancy for Odyssey. No target or future GP rows used."""
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from orbital_lab.engine import PORTABLE,DAY,MODELS,EVIDENCE
from orbital_lab.scenario import settings,forecast,encode
from research.cloud_exposure import probes,exposure,period,RADII,MU,R

METHODS=(*MODELS,'constant','untrained')
HORIZONS=(30,90,180)
SURV=Path('results/common-survival-v1/probabilities.csv')

@lru_cache(1)
def probabilities():
    if PORTABLE or not SURV.is_file():return None
    df=pd.read_csv(SURV,usecols=['id','h','cloud','panel','centered','joint_survival'],dtype={'id':str})
    source=SURV.with_name('conditional.npz')
    if source.is_file():
        with np.load(source) as z:paths=1-z['prob']
        if (paths.shape==(len(df),7) and np.all((paths>=0)&(paths<=1)) and
                np.allclose(paths.mean(1),df.joint_survival,rtol=0,atol=1e-10)):
            df[[f'path{i}' for i in range(7)]]=paths
    df=df[df.panel=='sync'].set_index(['cloud','h','id'],verify_integrity=True)
    return df

def weights(parent,h,ids):
    table=probabilities()
    if table is None:return None,None
    rows=table.reindex([(parent,h,k) for k in ids])
    w=1-rows.centered.to_numpy()
    if not np.all((w>=0)&(w<=1)):return None,None
    paths=rows.filter(regex='^path').to_numpy()
    return w,paths if paths.shape==(len(ids),7) else None

def supported(y):
    r=np.linalg.norm(y[:,:,:3],axis=2)
    return (np.isfinite(y).all(2)&(r>R)&(r*np.square(y[:,:,3:]).sum(2)<2*MU)).all(0)

def aggregate(f,mask,w):
    if not mask.any():return None
    out={}
    for k in ('mixed','fixed'):
        v=f[k][:,mask]
        out[k]=v.sum(1).round(12).tolist()
        if w is not None:
            out[k+'_survival']=np.einsum('por,o->pr',v,w[mask]).round(12).tolist()
    return out

def horizon(p,epoch,h,parent):
    t=np.arange(-3240.,3240.1,15.)
    center=epoch+h*DAY
    grid=probes()
    w,paths=weights(parent,h,p.ids)
    states={m:p.at(m,t+center) for m in METHODS}
    ok={m:supported(v) for m,v in states.items()}
    common=np.logical_and.reduce(list(ok.values()))
    models={}
    for m,y in states.items():
        use=ok[m]
        row=dict(valid=int(use.sum()),excluded=np.array(p.ids)[~use].tolist(),supported=None,common=None)
        if use.any():
            f=exposure(t,y[:,use],grid,n=512)
            prob=None if w is None else w[use]
            row['supported']=aggregate(f,np.ones(use.sum(),bool),prob)
            row['common']=aggregate(f,common[use],prob)
        if w is not None:row['excluded_survival_mass']=float(w[~use].sum())
        models[m]=row
    return dict(center_utc_s=center,common=int(common.sum()),common_ids=np.array(p.ids)[common].tolist(),
                remaining_paths=None if paths is None else paths.sum(0).tolist(),
                survival=None if w is None else w.tolist(),models=models)

@lru_cache(3)
def compute(parent,count,seed):
    p,epoch,total,_=forecast(parent,count,seed)
    grid=probes()
    return encode(dict(version='P3.1',parent=parent,seed=seed,count=count,ids=p.ids,cohort=total,
        issue_utc_s=epoch,artificial=PORTABLE,frame='TEME',radii_km=RADII.tolist(),probes=grid.tolist(),
        probe_columns=['altitude_km','inclination_deg','node_deg','phase_deg'],
        periods_s=period(grid[:,0]).tolist(),step_s=15,quadrature=512,
        units='Mean neighbors over one circular probe orbit. Multiply by period for fragment-seconds.',
        scope='Selected sample only. Excluded arcs are unsupported, not confirmed reentries. No collision probability.',
        survival_source='Centered sustained drag exit sensitivity, fixed geometry. Not measured survival.',
        remaining_source='Expected remaining sample across seven historical weather paths with residual drag uncertainty. Scenario range only.',
        evidence=EVIDENCE,horizons={h:horizon(p,epoch,h,parent) for h in HORIZONS}))

def analysis(payload):
    if set(payload)!={'parent','count','seed'}:raise ValueError('Expected parent, count and seed')
    c=settings(dict(mode='tracked',**payload))
    return compute(c['parent'],c['count'],c['seed'])
