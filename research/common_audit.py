"""Sensitivity to common-path dependence and finite historical support."""
import argparse
import numpy as np
import pandas as pd
from research.common_survival import distribution,read,ROOT,Path,MEMBERS
from research.common_weather import support,FIRST
from research.cloud_atmosphere import weather


def run(source,library,grid,out):
    out.mkdir(parents=True,exist_ok=False)
    d=read(source/'probabilities.csv')
    with np.load(source/'conditional.npz') as data:
        prob=data['prob']
    with np.load(grid/'paths.npz') as data:
        days,loc,starts=data['days'],data['loc'],data['starts']
    with np.load(library/'library.npz') as lib:
        flags=support(days,lib,weather()[0])
    assert np.allclose(prob.mean(1),d.joint)
    d['outside']=flags.any(1)[loc[d.row]]
    d['outside_flux81']=flags[:,2][loc[d.row]]
    rng=np.random.default_rng(322)
    summary=[]
    paths=[]
    for (panel,cloud,h),g in d.groupby(['panel','cloud','h']):
        q=g[g.status>=0]
        y=q.status.to_numpy()
        delta=(q.joint.to_numpy()-y)**2-(q.centered.to_numpy()-y)**2
        ix=rng.integers(len(q),size=(1000,len(q)))
        lo,hi=np.quantile(delta[ix].mean(1),[.025,.975])
        record=dict(panel=panel,cloud=cloud,h=h,n=len(g),outside=g.outside.sum(),
                    outside_flux81=g.outside_flux81.sum(),bootstrap_lo=lo,bootstrap_hi=hi)
        if panel=='sync':
            origin=loc[g.row]
            assert len(np.unique(origin))==1
            matrix=prob[g.index]
            stats=distribution(matrix)
            loo=[]
            for j in range(MEMBERS):
                sub=distribution(np.delete(matrix,j,axis=1))
                loo.append(sub['shared_sd'])
                paths.append(dict(cloud=cloud,h=h,rank=j+1,
                    archive_day=int(starts[origin[0],j]+FIRST),expected_exit=matrix[:,j].sum(),
                    sd_excluding=sub['shared_sd']))
            record.update(**stats,leave_one_min=min(loo),leave_one_max=max(loo))
        summary.append(record)
    pd.DataFrame(paths).to_csv(out/'members.csv',index=False,mode='x')
    stats=pd.DataFrame(summary)
    stats.to_csv(out/'audit.csv',index=False,mode='x')
    print(stats.query("h==180")[['panel','cloud','outside','bootstrap_lo','bootstrap_hi',
          'shared_sd','independent_sd','leave_one_min','leave_one_max']].round(5).to_string(index=False))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for k in ['source','library','grid','out']:cli.add_argument('--'+k,type=Path,required=True)
    run(**vars(cli.parse_args()))
