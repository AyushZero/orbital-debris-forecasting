"""Inference-only sensitivity to companion count and assignment on development clouds."""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
import torch,json
from research.r3_score import ROOT,H,FOLDS,cache,restore,rollout,decode
from research.cloud_phase import companions,BASE
OUT=ROOT.parent/'r4-v1'

@torch.no_grad()
def run(fold):
    torch.set_num_threads(1)
    c=cache()
    group=json.loads((BASE/'sync.json').read_text())
    k=np.where(c.sync & (c.family==fold))[0]
    rows=[group[i-(~c.sync).sum()] for i in k]
    assert [r['id'] for r in rows]==list(c.ids[k])
    nets=restore(fold,'peer')
    ctx={}
    for limit in [1,5,10,25,50]:
        ctx[str(limit)]=companions(rows,c.s[k],tuple(v[k] for v in c.new),limit)[0]
    torch.testing.assert_close(ctx['50'],c.test_peer[k])
    rng=np.random.default_rng(404)
    for j in range(5):
        ctx['perm'+str(j)]=ctx['50'][rng.permutation(len(k))]
    records=[]
    for h in H:
        with np.load(BASE/f'sync_{h}d.npz') as source:
            ref=dict(zip(source['ids'],source['reference']))
        take=np.array([i for i,key in enumerate(c.ids[k]) if key in ref])
        ix=k[take]
        q=np.stack([ref[i][:3] for i in c.ids[ix]])
        for name,context in ctx.items():
            peer=c.test_peer.clone()
            peer[k]=context
            steps=2*(h+1)+int(fold=='cosmos1408' and h>30)
            z,ok,_=rollout(c,nets,'peer',ix,c.s.new_tensor(h+c.delta[ix]),peer,steps)
            p,_,good=decode(z)
            error=np.where((ok&good).numpy(),np.linalg.norm(p.numpy()-q,axis=1),20000)
            for i,e in zip(ix,error):
                records.append(dict(id=c.ids[i],cloud=rows[np.searchsorted(k,i)]['cloud'],h=h,context=name,km=e))
    pd.DataFrame(records).to_csv(OUT/f'peer_{fold}.csv',mode='x',index=False)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:list(pool.map(run,FOLDS))
