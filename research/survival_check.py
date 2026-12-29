"""Exhaustive check of all outer and nested threshold searches."""
import argparse,json
import numpy as np
import pandas as pd
from research.survival_grid import ROOT,Path,FOLDS,GRID,H,NAMES,predict,read,cache,crossings


def run(source,out):
    out.mkdir(parents=True,exist_ok=False)
    c=cache()
    f=read(ROOT/'drag-rates-v3/prefix.csv')
    x=f[list(NAMES)].to_numpy()
    x=np.maximum(0,np.where(np.isfinite(x),x,x[:,1:2]))
    summary=[]
    for tag in ['outer',*['from_'+a for a in FOLDS]]:
        tab=read(source/(tag+'.csv'))
        k=tab.row.to_numpy()
        cut=tab[[str(h) for h in H]].to_numpy()
        if tag=='outer':
            z=f[['dynamic_start','dynamic_end','dynamic_tau']].to_numpy()
        else:
            w=json.loads((source/(tag[5:]+'.json')).read_text())['weights']
            z=predict(x[k],w).numpy()
        args=(c.s.numpy()[k],z,c.delta[k,None]+np.array(H),c.f.numpy()[k],c.loc.numpy()[k]*185,
              c.dynamic.log.numpy(),c.dynamic.cos.numpy())
        rows=np.arange(len(k))
        for i in range(len(GRID)):
            result=crossings(*args,rows,np.full(len(k),i),2)
            np.testing.assert_array_equal(result,cut<=i,err_msg=f'{tag} grid {i}')
            summary.append(dict(tag=tag,grid=i,n=len(k),checks=result.size,exits=result.sum()))
        print(tag,'verified',flush=True)
    pd.DataFrame(summary).to_csv(out/'grid.csv',mode='x',index=False)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for k in ['source','out']:cli.add_argument('--'+k,type=Path,required=True)
    run(**vars(cli.parse_args()))
