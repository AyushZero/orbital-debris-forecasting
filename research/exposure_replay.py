"""Rebuild fixed forecasts from development prefixes only, then score separately."""
import argparse,json,time
from pathlib import Path
import numpy as np
import torch
from research.pass_inputs import BASE,ROOT,DAY
from research.pass_replay import sgp,learned,event
from research.cloud_exposure import exposure,probes,RADII,MU

MODELS=('sgp4','shared','regression')
FAMILIES=('cosmos1408','both2009','fengyun')
H=(30,90,180)


def prefixes():
    data=json.loads((BASE/'sync.json').read_text())
    return [{k:r[k] for k in ('cloud','issue','id','history','times')} for r in data]


def models(batch,clock):
    yield 'sgp4',sgp([r['history'][-1] for r in batch],clock)
    # Keep temporary torch arrays bounded on CPU.
    parts={'shared':[],'regression':[]}
    chunk=max(32,85000//len(clock))
    for start in range(0,len(batch),chunk):
        for name,values in learned(batch[start:start+chunk],clock):
            parts[name].append(values)
    for name in ('shared','regression'):
        yield name,np.concatenate(parts.pop(name),axis=1)


def valid(y):
    r=np.linalg.norm(y[:,:,:3],axis=2)
    v2=(y[:,:,3:]**2).sum(2)
    return (np.isfinite(y).all(2)&(r>6378.135)&(r*v2<2*MU)).all(0)


def save(out,model,ids,t,y,targets,n):
    k=valid(y)
    if not k.any():
        raise ValueError(model)
    z=exposure(t,y[:,k],targets,n=n)
    np.savez_compressed(out/(model+'.npz'),ids=ids,ok=k,state=y[len(t)//2],**z)
    print(out.name,model,len(ids),sum(k),flush=True)


def run(out,step,fine):
    torch.set_num_threads(1)
    out.mkdir(exist_ok=False)
    t=np.arange(-3240.,3240.1,step)
    targets=probes()
    if fine:
        # One phase per plane. Phase cycles across node choices.
        targets=targets[np.arange(48)*4+np.arange(48)%4]
    np.savez(out/'protocol.npz',t=t,targets=targets,radii=RADII)
    data=prefixes()
    for h in H:
        for family in FAMILIES:
            path=out/f'{family}_{h}'
            path.mkdir()
            batch=[r for r in data if event(r['cloud'])==family]
            ids=np.array([r['id'] for r in batch])
            assert len(set(ids))==len(ids)
            centers={r['issue']+h*DAY for r in batch}
            assert len(centers)==1
            clock=centers.pop()+t
            for m,y in models(batch,clock):
                save(path,m,ids,t,y,targets,1024 if fine else 512)
            del y
            # Reference-only data never define the output IDs, horizon or target geometry.
            refs=[b for b in json.loads((ROOT/f'{h}.json').read_text()) if b['confirmed']
                  and event(b['prefix']['cloud'])==family]
            assert all(r['center']==clock[len(t)//2] for r in refs)
            keys=np.array([r['prefix']['id'] for r in refs])
            with np.load(Path('results/pass-replay-v1')/(path.name+'.npz')) as old:
                np.testing.assert_array_equal(keys,old['ids'])
                for m in MODELS:
                    with np.load(path/(m+'.npz')) as z:
                        loc={k:i for i,k in enumerate(z['ids'])}
                        new=z['state'][[loc[k] for k in keys]]
                        prev=old[m][30]
                        ok=np.isfinite(prev).all(1)&np.isfinite(new).all(1)
                        np.testing.assert_allclose(new[ok],prev[ok],atol=2e-7,rtol=0)
                for m in ('target','later'):
                    if fine and m=='later':
                        continue
                    y=sgp([r[m] for r in refs],clock)
                    if m=='target':
                        np.testing.assert_allclose(y[len(t)//2],old[m][30],atol=1e-8,rtol=0)
                    save(path,m,keys,t,y,targets,1024 if fine else 512)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    cli.add_argument('--fine',action='store_true')
    args=cli.parse_args()
    run(args.out,5 if args.fine else 15,args.fine)
