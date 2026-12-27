"""ESA training subset only. Treat orientation and combined radius as scenarios."""
import numpy as np
import pandas as pd
from sklearn.metrics import fbeta_score
from research.r5_encounters import OUT,pc

def covariance(r,key):
    s=np.array([getattr(r,key+'_sigma_'+k) for k in 'rtn'])
    a,b,c=[getattr(r,key+'_'+k) for k in ('ct_r','cn_r','cn_t')]
    if not np.all(s>0):raise ValueError
    return np.outer(s,s)*np.array([[1,a,b],[a,1,c],[b,c,1]])

def main():
    df=pd.read_csv('data/raw/esa_train.csv',low_memory=False)
    prior=pd.read_csv('results/esa-risk-v1/predictions.csv').set_index('id')
    x=df[df.time_to_tca>=0].sort_values('time_to_tca',kind='stable')
    last=x.drop_duplicates('event_id').set_index('event_id').loc[prior.index]
    early=x[x.time_to_tca>=2].drop_duplicates('event_id').set_index('event_id').loc[prior.index]
    np.testing.assert_allclose(early.risk,prior.latest)
    assert (last.time_to_tca<1).all() and np.array_equal(last.risk>=-6,prior.label)
    y=last.risk>=-6
    f2=fbeta_score(y,early.risk>=-6,beta=2)
    score=[]
    for name,fn in [('log10',lambda s:s),('probability',lambda s:10.**s)]:
        mse=((fn(last.risk[y])-fn(early.risk[y]))**2).mean()
        score.append(dict(space=name,n=len(y),positive=y.sum(),f2=f2,mse=mse,ratio=mse/f2))
    out=[]
    for r in early.itertuples():
        row=dict(id=r.Index,risk=r.risk,final=last.loc[r.Index,'risk'],valid=False)
        out.append(row)
        pos,vel=[np.array([getattr(r,'relative_'+key+'_'+k) for k in 'rtn']) for key in ['position','velocity']]
        try:
            a,b=[covariance(r,k) for k in 'tc']
            if not np.isfinite(np.r_[pos,vel,a.flatten(),b.flatten(),r.t_j2k_sma]).all() or r.t_j2k_sma<=0:continue
            if min(np.linalg.eigvalsh([a,b]).flatten())<=0 or np.linalg.norm(vel)<1e-6:continue
            # Approximate secondary transverse direction with circular target and common radial.
            angle=np.arctan2(vel[2],1000*np.sqrt(398600.8/r.t_j2k_sma)+vel[1])
            c,s=np.cos(angle),np.sin(angle)
            rot=np.array([[1,0,0],[0,c,-s],[0,s,c]])
            cov=a+rot@b@rot.T
            values={f'r{h}':pc(pos,vel,cov,h) for h in (1,5,10)}
            aligned=pc(pos,vel,a+b,5)
            row.update(valid=True,aligned=aligned,**values)
        except (ValueError,ArithmeticError,np.linalg.LinAlgError):continue
    q=pd.DataFrame(out)
    q.to_csv(OUT/'esa.csv',mode='x',index=False)
    pd.DataFrame(score).to_csv(OUT/'challenge.csv',mode='x',index=False)
    print(score)
    print(q.valid.sum(),len(q))
    print((q[['r1','r5','r10','aligned']]>=1e-6).sum(),((q.r5>=1e-6)!=(q.aligned>=1e-6)).sum())
if __name__=='__main__':main()
