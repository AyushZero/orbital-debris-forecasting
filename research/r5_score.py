"""Development-only family transfer. No target residual enters scale selection."""
import numpy as np
import pandas as pd
from research.r5_paths import cache,OUT,ROOT,FOLDS,H,path_file
from research.cloud_cal_audit import load,energy,PENALTY

def scale(err,r,cal):
    assert cal.any()
    return np.quantile(err[cal]/np.maximum(1,r[cal]),.8,method='higher')

def main():
    c=cache()
    detail=pd.read_csv(ROOT.parent/'cloud-alt-v1/detail.csv',dtype={'id':str})
    scores=[]; factors=[]
    for panel in ('original','sync'):
        for h in H:
            ids,q,states,prior,_=load(panel,h)
            old=detail[(detail.panel==panel)&(detail.h==h)].set_index('id').loc[ids].copy()
            old['baseline_energy']=energy(prior,q)
            for fold in FOLDS:
                with np.load(path_file(fold,h)) as a:
                    mask=c.sync[a['k']]==(panel=='sync')
                    k=a['k'][mask]
                    test=a['test'][mask]
                    paths=a['y'][:,mask]
                assert (c.family[k[~test]]!=fold).all() and c.val[k[~test]].all()
                i=old.index.get_indexer(c.ids[k])
                assert min(i)>=0
                center=paths[0]
                y=paths[1:]
                live=center[:,6].astype(bool)
                ok=y[:,:,6].astype(bool)
                err=np.where(live,np.linalg.norm(center[:,:3]-q[i,:3],axis=1),PENALTY)
                dev=np.where(ok&live,np.linalg.norm(y[:,:,:3]-center[:,:3],axis=2),PENALTY)
                raw=np.quantile(dev,.8,axis=0,method='higher')
                mult=scale(err,raw,~test)
                factors.append(dict(panel=panel,h=h,fold=fold,n=sum(~test),factor=mult))
                out=old.iloc[i[test]][['cloud','panel','h','transfer_km','baseline_energy']].copy()
                out['err']=err[test]
                out['valid']=live[test]
                out['stable']=(live&ok.all(0))[test]
                out['exits']=(~ok[:,test]).sum(0)
                out['raw']=raw[test]
                out['adjusted']=np.minimum(PENALTY,mult*np.maximum(1,raw[test]))
                out['energy']=energy(y[:,test],q[i[test]])
                out['energy12']=energy(y[:12,test],q[i[test]])
                out['raw12']=np.quantile(dev[:12,test],.8,axis=0,method='higher')
                with np.load(ROOT/f'{fold}_decay_{h}.npz') as a:
                    ref=a['states'][np.searchsorted(a['ix'],k[test])]
                    out['center_shift']=np.linalg.norm(ref[:,:3]-center[test,:3],axis=1)
                    assert np.array_equal(ref[:,6],live[test])
                    assert out.center_shift.max()<.001
                scores.append(out.reset_index())
    df=pd.concat(scores,ignore_index=True)
    assert len(df)==len(detail) and not df.duplicated(['panel','id','h']).any()
    results=[]
    for (panel,h),g in df.groupby(['panel','h']):
        for name,x in [('all',g),*g.groupby('cloud')]:
            for mask,z in [('all',x),('live',x[x.valid]),('stable',x[x.stable])]:
                for method in ['raw','adjusted','transfer_km']:
                    r=z[method]
                    delta=z.err-r
                    results.append(dict(panel=panel,h=h,cloud=name,mask=mask,method=method,n=len(z),
                       coverage=(delta<=0).mean(),radius=r.median(),loss=np.maximum(.8*delta,-.2*delta).mean(),
                       invalid=(~z.valid).sum(),exits=z.exits.sum(),full_penalty=(r>=PENALTY).sum(),
                       energy=z.energy.mean(),baseline=z.baseline_energy.mean(),
                       energy12=z.energy12.mean(),coverage12=(z.err<=z.raw12).mean()))
    res=pd.DataFrame(results)
    for key,table in [('scores',df),('scales',pd.DataFrame(factors)),('coverage',res)]:
        table.to_csv(OUT/(key+'_aligned.csv'),mode='x',index=False)
    print(df.center_shift.describe())
    print(res.query("cloud=='all' and mask=='all'").round(3).to_string(index=False))
if __name__=='__main__':main()
