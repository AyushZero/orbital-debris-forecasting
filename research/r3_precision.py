"""Fixed-weight convergence check of evolving profile forecasts at day 180."""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
import torch
from research.r3_score import cache,restore,rollout,decode,ROOT
from research.cloud_panel import OUT
from research.r3_audit import write

@torch.no_grad()
def probe(mode):
    c=cache()
    nets=restore('cosmos1408',mode)
    with np.load(OUT/'sync_180d.npz') as src:
        lookup={i:r for i,r in zip(src['ids'],src['reference'])}
    k=np.where(c.sync&(c.family=='cosmos1408')&np.isin(c.ids,list(lookup)))[0]
    q=np.stack([lookup[i][:3] for i in c.ids[k]])
    d=c.s.new_tensor(180+c.delta[k])
    with np.load(ROOT/f'cosmos1408_{mode}_180.npz') as a:
        initial=a['states'][np.isin(a['ix'],k)]
    rows=[]
    for steps in (363,726,1452,2904):
        z,ok,_=rollout(c,nets,mode,k,d,c.test_peer,steps)
        p,v,valid=decode(z)
        live=(ok&valid).numpy()
        p=p.numpy()
        if steps==363:
            np.testing.assert_allclose(p,initial[:,:3],atol=1e-4)
            last=p
        delta=np.linalg.norm(p-last,axis=1)[live]
        err=np.where(live,np.linalg.norm(q-p,axis=1),20000.)
        rows.append(dict(model=mode,steps=steps,median=np.median(err),p90=np.quantile(err,.9),
                         flips=sum(live!=initial[:,6].astype(bool)),median_shift=np.median(delta),p99_shift=np.quantile(delta,.99)))
        last=p
    return rows
if __name__=='__main__':
    with ProcessPoolExecutor(2) as pool:write(sum(pool.map(probe,('decay','peer')),[]),'precision')
