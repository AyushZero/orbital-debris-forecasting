"""Score frozen ensembles on development only. Matched times and nominal decay clocks kept separate."""
import json,time
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
import numpy as np
import torch
from research.r3_train import cache,H,FOLDS,ROOT,MODES,Companion,rollout,decode

def restore(fold,mode):
    nets=[]
    for seed in range(5):
        fit=json.loads((ROOT/f'{fold}_{mode}_{seed}.json').read_text())
        assert (fit['fold'],fit['mode'],fit['seed'])==(fold,mode,seed)
        assert fit['chosen']==min(fit['history'],key=lambda r:r[2])[0]
        net=Companion()
        net.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in fit['weights'].items()})
        nets.append(net.eval())
    return nets

def shuffled(c,fold):
    rng=np.random.default_rng(343)
    x=c.test_peer.clone()
    # Synchronized peers share one issue date. No cross-date permutation.
    k=np.flatnonzero((c.family==fold)&c.sync)
    x[k]=x[rng.permutation(k)]
    return x

@torch.no_grad()
def worker(fold):
    c=cache()
    ids=np.flatnonzero(c.family==fold)
    meta=pd.read_csv(ROOT.parent/'r12-v1/objects.csv',dtype={'id':str})
    motion=pd.read_csv(ROOT.parent/'r12-v1/motion2_sync.csv',dtype={'id':str})
    for label in (*MODES,'empty','shuffled'):
        mode='peer' if label in ('empty','shuffled') else label
        peer={'empty':torch.zeros_like(c.test_peer),'shuffled':shuffled(c,fold)}.get(label,c.test_peer)
        nets=restore(fold,mode)
        for h in H:
            path=ROOT/f'{fold}_{label}_{h}.npz'
            if path.exists():continue
            tic=time.monotonic()
            lookup=meta[meta.h==h].set_index(['panel','id']).actual_days.to_dict()
            gp=motion[motion.h==h].set_index('id').epoch_days.dropna().to_dict()
            nominal=h+c.delta[ids]
            d=np.array([lookup.get(('sync' if c.sync[i] else 'original',c.ids[i]),nominal[j]) for j,i in enumerate(ids)])
            # Extra rows for decay on the nominal date, turns at actual GP epoch.
            extra=np.where(abs(nominal-d)>1e-7)[0] if label in ('legacy','exposure','decay','peer') else np.array([],int)
            aux=np.array([j for j,i in enumerate(ids) if c.sync[i] and c.ids[i] in gp],int)
            days=np.r_[d,nominal[extra],[gp[c.ids[ids[j]]] for j in aux]]
            ix=np.r_[ids,ids[extra],ids[aux]]
            steps=max(2*(h+1),int(np.ceil(2*days.max())))
            assert max(days)<=steps/2+1e-6
            z,ok,_=rollout(c,nets,mode,ix,c.s.new_tensor(days),peer,steps)
            n=len(ids)
            p,v,good=decode(z[:n])
            states=np.column_stack([p,v,good&ok[:n]])
            assert np.isfinite(states[states[:,6]==1]).all()
            live=ok[:n].numpy().copy()
            live[extra]=ok[n:n+len(extra)].numpy()
            turns=np.column_stack([(z[:,3]+z[:,4])/(2*np.pi),z[:,5],ok])
            phase=turns[:n].copy()
            phase[aux]=turns[n+len(extra):]
            temp=path.with_suffix('.tmp.npz')
            np.savez(temp,ix=ids,d=d,states=states,live=live,phase=phase)
            temp.replace(path)
            print(path.name,round(time.monotonic()-tic,2),flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:list(pool.map(worker,FOLDS))
