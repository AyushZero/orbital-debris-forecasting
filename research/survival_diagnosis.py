"""Population overlap and structural support audit. No scoring changes."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from research.survival_grid import read,cache,GRID,ROOT,cohorts
from research.geometry_drag import integrate


def run(source,out):
    out.mkdir(parents=True,exist_ok=False)
    d=read(source/'probabilities.csv')
    groups=[]
    for h,q in d[d.family=='cosmos1408'].groupby('h'):
        ids=set(q[(q.status>=0)&(q.panel=='original')].id)&set(q[(q.status>=0)&(q.panel=='sync')].id)
        for panel,g in q[q.id.isin(ids)].groupby('panel'):
            for name in ['geometry','p_exit','centered']:
                residual=g[name].to_numpy(float)-g.status.to_numpy()
                groups.append(dict(h=h,panel=panel,n=len(g),model=name,known_exits=g.status.sum(),
                                   bias=residual.mean(),brier=np.mean(residual**2)))
    table=pd.DataFrame(groups)
    table.to_csv(out/'common.csv',mode='x',index=False)
    print(table[table.h==180].round(4).to_string(index=False))
    c=cache()
    cohorts(c)
    prefix=read(ROOT/'drag-rates-v3/prefix.csv')
    failed=d[((d.cut==0)&(d.status==0))|((d.cut==len(GRID))&(d.status==1))].copy()
    k=failed.row.to_numpy()
    assert np.array_equal(prefix.id.to_numpy()[k],failed.id)
    z=prefix[['dynamic_start','dynamic_end','dynamic_tau']].to_numpy()[k]
    failed['start']=z[:,0]
    failed['equilibrium']=z[:,1]
    for m in [8.,16.,32.]:
        trial=z.copy()
        trial[:,1]*=m
        days=c.delta[k]+failed.h.to_numpy()
        y=integrate(c.s.numpy()[k],trial,days[:,None],c.f.numpy()[k],c.loc.numpy()[k]*185,
                    c.dynamic.log.numpy(),c.dynamic.cos.numpy(),np.ones(len(k)))
        failed[f'exit_{int(m)}']=np.isnan(y[:,0,0])
    assert np.array_equal(failed.exit_8,failed.cut==0)
    failed.to_csv(out/'support_failures.csv',index=False,mode='x')
    print(failed[['id','h','start','equilibrium','exit_8','exit_16','exit_32']].to_string(index=False))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for k in ['source','out']:cli.add_argument('--'+k,type=Path,required=True)
    run(**vars(cli.parse_args()))
