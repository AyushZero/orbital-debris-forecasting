"""Same-clock development conjunction replay. TEME km and km/s."""
import argparse,json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import torch
from sgp4.api import Satrec,WGS72
from orbital_lab.conjunction import screen
from research.pass_inputs import ROOT,H,BASE,DAY
from research.decay_audit import inputs,parameters,event,evolve


def sgp(pairs,clock):
    jd,part=np.divmod(clock,DAY)
    y=np.full((len(clock),len(pairs),6),np.nan)
    for i,pair in enumerate(pairs):
        if pair is None:
            continue
        sat=Satrec.twoline2rv(*pair,WGS72)
        status,p,v=sat.sgp4_array(2440587.5+jd,part/DAY)
        if not status.any():
            y[:,i]=np.column_stack((p,v))
    return y


@torch.no_grad()
def learned(rows,clock):
    s=inputs(rows)[0]
    group=SimpleNamespace(s=s,ids=np.array([r['id'] for r in rows]),
                          family=np.array([event(r['cloud']) for r in rows]))
    origins=np.array([r['times'][-1] for r in rows])
    d=s.new_tensor((clock[:,None]-origins)/DAY).reshape(-1)
    if d.min()<=0:
        raise ValueError('Nonprospective origin')
    for m,z in parameters(rows,group).items():
        p,v,valid=evolve(s.repeat(len(clock),1),d,z.repeat(len(clock),1))
        y=torch.cat([p,v],1).numpy().reshape(len(clock),len(rows),6)
        y[:,~valid.numpy().reshape(len(clock),len(rows)).all(0)]=np.nan
        yield m,y


def forecasts(batch,clock,h):
    for k in ('target','later','latest'):
        yield k,sgp([b[k] for b in batch],clock)
    for src,tag in [('prefix',''),('update','fresh_')]:
        if h==1 and tag:
            continue
        rows=[b[src] for b in batch]
        yield tag+'sgp4',sgp([r['history'][-1] for r in rows],clock)
        for m,y in learned(rows,clock):
            yield tag+m,y


def run(out,step,horizons):
    torch.set_num_threads(1)
    out.mkdir(exist_ok=False,parents=True)
    t=np.arange(0.,3601.,step)
    for h in horizons:
        data=json.loads((ROOT/f'{h}.json').read_text())
        with np.load(BASE/f'sync_{h}d.npz') as archive:
            assert archive['ids'].tolist()==[b['prefix']['id'] for b in data]
            check=archive['reference']
        for center in sorted(set(r['center'] for r in data)):
            indices=[i for i,r in enumerate(data) if r['center']==center and r['confirmed']]
            batch=[data[i] for i in indices]
            family=event(batch[0]['prefix']['cloud'])
            assert all(event(b['prefix']['cloud'])==family for b in batch)
            ids=[b['prefix']['id'] for b in batch]
            assert len(set(ids))==len(ids)
            name=out/f'{family}_{h}'
            store=dict(ids=ids,t=t)
            hits={}
            for m,y in forecasts(batch,center+t-1800,h):
                if m=='target':
                    np.testing.assert_allclose(y[len(t)//2],check[indices],rtol=0,atol=1e-6)
                y[:,~np.isfinite(y).all((0,2))]=np.nan
                good=np.isfinite(y[0,:,0])
                keep=np.flatnonzero(good)
                found=screen(np.ascontiguousarray(y[:,keep]),t,50.)
                for a in found:
                    for key in ['i','j']:
                        a[key]=int(keep[a[key]])
                hits[m]=found
                store[m]=y
            np.savez(name.with_suffix('.npz'),**store)
            name.with_suffix('.json').write_text(json.dumps(hits))
            print(name,len(ids),len(hits['target']),flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    cli.add_argument('--step',type=int,choices=(15,60),default=60)
    cli.add_argument('--horizons',nargs='+',type=int,default=H)
    run(**vars(cli.parse_args()))
