"""Matched passive transfer. References do not enter the network or GP inputs."""
from datetime import datetime,timezone
import argparse,json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pandas as pd
import torch
from sgp4.api import Satrec,WGS72
from research.precise_predict import LEADS,DAY,history,parameters,FOLDS,evolve,inputs
from research.passive_observations import OUT,IDS
from research.passive_reference import DEST

GP=Path('results/passive-gp-v1')


def catalogue():
    data={k:{} for k in IDS}
    for year in (2022,2023):
        for k,track in json.loads((GP/f'{year}.json').read_text()).items():
            for t,p in track.items():
                if datetime.fromtimestamp(float(t),timezone.utc).year==year:
                    data[k][float(t)]=p
    return data


def single(track,epoch,t):
    if epoch is None:
        return np.full(3,np.nan)
    sat=Satrec.twoline2rv(*track[epoch],WGS72)
    day,sec=divmod(t,DAY)
    code,p,_=sat.sgp4(2440587.5+day,sec/DAY)
    return p if not code else np.full(3,np.nan)


@torch.no_grad()
def forecast(clocks,keys,source,out):
    gp=catalogue()
    rows=[]
    ledger=[]
    unique={}
    ix=[]
    for i,(clock,k) in enumerate(zip(clocks,keys,strict=True)):
        track=gp[k]
        near=min(track,key=lambda t:abs(t-clock))
        if abs(near-clock)>DAY/4:
            near=None
        for h in LEADS:
            cutoff=clock-h*DAY
            prefix=history(track,cutoff)
            row=dict(i=i,source=source,sat=IDS[k],t=clock,lead=h,eligible=bool(prefix),near=near)
            ledger.append(row)
            if not prefix:
                continue
            signature=k,tuple(prefix['times'])
            if signature not in unique:
                unique[signature]=len(rows)
                rows.append(dict(id=k,**prefix))
            ix.append(unique[signature])
            row.update(origin=prefix['times'][-1],idx=len(ix)-1)
    meta=pd.DataFrame(ledger)
    meta.to_csv(out/(source+'_ledger.csv'),index=False)
    part=meta[meta.eligible]
    d=(part.t-part.origin).to_numpy()/DAY
    assert np.all(d>=part.lead.to_numpy()-1e-10)
    print(source,len(ix),len(ledger),len(rows),flush=True)
    s=inputs(rows)[0]
    fits={}
    for fold in FOLDS:
        ctx=SimpleNamespace(s=s,ids=np.array([r['id'] for r in rows]),family=np.full(len(rows),fold))
        for m,z in parameters(rows,ctx).items():
            fits.setdefault(m,[]).append(z)
    models={}
    for m,values in fits.items():
        z=torch.stack(values).mean(0)
        p,_,valid=evolve(s[ix],s.new_tensor(d),z[ix])
        p[~valid]=float('nan')
        models[m]=p.numpy()
    for m,field in [('sgp4','origin'),('proxy','near')]:
        models[m]=np.array([single(gp[keys[r.i]],getattr(r,field) if pd.notna(getattr(r,field)) else None,r.t)
                             for r in part.itertuples()])
    np.savez(out/(source+'.npz'),**models)
    print({m:int(np.isfinite(x).all(1).sum()) for m,x in models.items()},flush=True)


def run(out,source=OUT,reference=DEST):
    torch.set_num_threads(1)
    out.mkdir(exist_ok=False)
    passes=pd.read_csv(source/'passes.csv',dtype={'key':str})
    with np.load(source/'geometry.npz') as g:
        forecast(g['bounce'],passes[passes.usable].key.to_numpy(),'laser',out)
    centers=pd.read_csv(reference/'centers.csv',dtype={'key':str})
    forecast(centers.t.to_numpy(),centers.key.to_numpy(),'orbit',out)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    run(cli.parse_args().out)
