"""Independently reload saved development weights. Compare old and corrected inputs."""
import argparse,json
from pathlib import Path
import torch
import numpy as np
import pandas as pd
from research.drag_rates import forecast
from research.drag_study import BASE
from research.drag_summary import limits


def run(source,out):
    torch.set_num_threads(1)
    out.mkdir(parents=True,exist_ok=False)
    def read(name):return pd.read_csv(source/(name+'.csv'),dtype={'id':str})
    df=read('fixed')
    check=[]
    for panel in ['original','sync']:
        rows=json.loads((BASE/(panel+'.json')).read_text())
        lookup={r['id']:{k:r[k] for k in ('id','cloud','times','issue','history')} for r in rows}
        with np.load(BASE/(panel+'_180d.npz')) as b:
            q=df[(df.panel==panel)&(df.h==180)]
            assert np.array_equal(q.id,b['ids'])
            data=[lookup[i] for i in q.id]
            d=(b['times']-np.array([r['issue'] for r in data]))/86400
            p,v,ok=forecast(data,d,source)
            e=np.where(ok.numpy(),np.linalg.norm(p.numpy()-b['reference'][:,:3],axis=1),20000.)
            np.testing.assert_allclose(q.dynamic,e,atol=.001,rtol=0)
            check.append(dict(panel=panel,n=len(e),max_km=max(abs(q.dynamic-e))))
    pd.DataFrame(check).to_csv(out/'replay.csv',mode='x',index=False)
    p=read('prefix')
    g=read('rates').query("cloud=='cosmos1408' and h==180 and consistent==1").copy()
    g['upper']=limits(p)[g.row,1]
    g['above']=g.motion_c>g.upper
    g['ratio']=g.dynamic_motion/g.motion_c
    matched=g[g.duplicated('id',keep=False)]
    assert matched.id.nunique()*2==len(matched)
    result=matched.groupby('panel').agg(n=('id','size'),above=('above','sum'),ratio=('ratio','median'),
                                      observed=('motion_c','median'),upper=('upper','median'))
    result.to_csv(out/'common.csv',mode='x')
    print(check,result)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for name in ['source','out']:cli.add_argument('--'+name,type=Path,required=True)
    run(**vars(cli.parse_args()))
