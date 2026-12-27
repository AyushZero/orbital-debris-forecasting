"""Post hoc dependence diagnostic on synchronous stable matched sets."""
import pandas as pd
import numpy as np
from scipy.spatial.distance import cdist
from research.r5_paths import OUT,BASE,cache,path_file,H,FOLDS

def score(y,target):
    center=y.mean(1)
    return np.linalg.norm(center-target,axis=1).mean()-.5*cdist(center,center).mean()

def main():
    rng=np.random.default_rng(505)
    c=cache()
    detail=pd.read_csv(OUT/'scores_aligned.csv',dtype={'id':str})
    rows=[]
    for h in H:
        with np.load(BASE/f'sync_{h}d.npz') as f:
            truth=pd.DataFrame(f['reference'][:,:3],index=f['ids'])
        x=detail.query("panel=='sync' and h==@h").set_index('id')
        for fold in FOLDS:
            with np.load(path_file(fold,h)) as a:
                take=a['test']&c.sync[a['k']]
                ids=c.ids[a['k'][take]]
                y=a['y'][1:,take,:3]
            for cloud,g in x.loc[ids].groupby('cloud'):
                keys=g.index[g.stable]
                p=y[:,pd.Index(ids).get_indexer(keys)]
                target=truth.loc[keys].values.mean(0)
                ref=[]
                for _ in range(100):
                    perm=rng.random(p.shape[:2]).argsort(axis=0)
                    ref.append(score(np.take_along_axis(p,perm[:,:,None],axis=0),target))
                rows.append(dict(h=h,cloud=cloud,n=len(keys),total=len(g),
                    joint=score(p,target),independent=np.mean(ref),sd=np.std(ref)))
    t=pd.DataFrame(rows)
    print(t.round(1).to_string(index=False))
    t.to_csv(OUT/'centroid.csv',index=False,mode='x')
if __name__=='__main__':main()
