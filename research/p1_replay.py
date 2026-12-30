"""P1 frozen development-only replay. Geometry generated without outcomes."""
from pathlib import Path
from types import SimpleNamespace
import json,time,argparse
import numpy as np
import torch
from research.exposure_replay import prefixes,DAY,H,FAMILIES,probes,sgp,save,event
from research.decay_audit import inputs,parameters,evolve,ARCHIVE,OUT as REG
from research.periodic_replay import LAUNCH

ROOT=Path('results/p1-replay-v1')
MODELS=('sgp4','constant','untrained','regression','shared')

def validate(rows):
    if len(rows)!=3312 or len({r['id'] for r in rows})!=len(rows):raise ValueError('Cohort')
    for r in rows:
        t=np.array(r['times'])
        if (set(r)!={'id','times','issue','cloud','history'} or len(t)<3 or
            not 0<=r['issue']-t[-1]<=DAY or t[0]<r['issue']-14*DAY or
            not np.all(np.diff(t)>0) or t[-1]-t[0]<7*DAY):raise ValueError('Noncausal prefix')
        for a,b in r['history']:
            if a[2:7]!=r['id'] or b[2:7]!=r['id'] or a[9:14]!=LAUNCH[r['cloud']]:
                raise ValueError('Identity')
    for g in FAMILIES:
        x,y=[json.loads((p/(g+'.json')).read_text()) for p in (ARCHIVE,REG)]
        if any(x[k]!=y[k] for k in ('ids','mu','sd')):raise ValueError('Fold mismatch')
        if set(x['ids'])&{r['id'] for r in rows if event(r['cloud'])==g}:raise ValueError('Overlap')

def controls(a):
    recent,median,trend=a.T
    return dict(constant=torch.stack((recent,recent,torch.ones_like(recent)),1),
        untrained=torch.stack((recent,(median+trend)/2,torch.full_like(recent,2*np.sqrt(60))),1))

def propagate(s,z,origin,clock):
    d=s.new_tensor((clock[:,None]-origin)/DAY).reshape(-1)
    if d.min()<=0:raise ValueError('Clock')
    p,v,ok=evolve(s.repeat(len(clock),1),d,z.repeat(len(clock),1))
    values=torch.cat([p,v],1).numpy().reshape(len(clock),len(origin),6)
    values[:,~ok.numpy().reshape(len(clock),-1).all(0)]=np.nan
    return values

@torch.no_grad()
def run(out=ROOT,fine=False):
    torch.set_num_threads(1)
    rows=prefixes()
    validate(rows)
    out.mkdir(exist_ok=False)
    grid=probes()
    if fine:grid=grid[np.arange(48)*4+np.arange(48)%4]
    t=np.arange(-3240.,3240.1,5 if fine else 15)
    np.savez(out/'protocol.npz',targets=grid,t=t)
    for g in FAMILIES:
        batch=[r for r in rows if event(r['cloud'])==g]
        ids=np.array([r['id'] for r in batch])
        cuts={r['issue'] for r in batch}
        assert len(cuts)==1
        cut=cuts.pop()
        origin=np.array([r['times'][-1] for r in batch])
        s,_,a=inputs(batch)
        z=controls(a)
        z.update(parameters(batch,SimpleNamespace(s=s,ids=ids,family=np.repeat(g,len(ids)))))
        for h in H:
            folder=out/f'{g}_{h}'
            folder.mkdir()
            clock=cut+h*DAY+t
            for m in MODELS:
                if m=='sgp4':y=sgp([r['history'][-1] for r in batch],clock)
                else:
                    step=120000//len(clock)
                    y=np.concatenate([propagate(s[i:i+step],z[m][i:i+step],origin[i:i+step],clock)
                                      for i in range(0,len(ids),step)],axis=1)
                save(folder,m,ids,t,y,grid,1024 if fine else 512)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,default=ROOT)
    cli.add_argument('--fine',action='store_true')
    args=cli.parse_args()
    run(args.out,args.fine)
