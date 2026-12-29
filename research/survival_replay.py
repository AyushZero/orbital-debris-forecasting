"""Rebuild the survival forecasts without any target, status or cached weather arrays."""
import argparse,json
import torch
import pandas as pd
import numpy as np
from research.survival_model import forecast,H,Path,read
from research.decay_audit import BASE


def run(source,out):
    torch.set_num_threads(1)
    out.mkdir(parents=True,exist_ok=False)
    d=read(source/'probabilities.csv')
    audit=[]
    for panel in ['original','sync']:
        rows=json.loads((BASE/(panel+'.json')).read_text())
        prefixes=[{k:r[k] for k in ['id','times','history','issue','cloud']} for r in rows]
        ref=d[d.panel==panel].pivot(index='id',columns='h',values='p_survive')
        y=ref.loc[[r['id'] for r in prefixes],list(H)].to_numpy()
        result=forecast(prefixes,source,details=True)
        pred=result['p_survive']
        def matrix(col):
            return d[d.panel==panel].pivot(index='id',columns='h',values=col).loc[ref.index,list(H)].reindex(
                [r['id'] for r in prefixes]).to_numpy()
        np.testing.assert_allclose(result['centered_survival'],1-matrix('centered'),atol=1e-12,rtol=0)
        from research.survival_grid import GRID
        np.testing.assert_array_equal(result['no_grid_exit'],matrix('cut')==len(GRID))
        np.testing.assert_array_equal(result['all_grid_exit'],matrix('cut')==0)
        np.testing.assert_allclose(pred,y,rtol=0,atol=1e-12)
        assert np.all(np.diff(pred,axis=1)<=0)
        audit.append(dict(panel=panel,n=y.size,max_abs_error=np.max(abs(y-pred))))
        print(audit[-1],flush=True)
    pd.DataFrame(audit).to_csv(out/'replay.csv',mode='x',index=False)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for k in ['source','out']:cli.add_argument('--'+k,type=Path,required=True)
    run(**vars(cli.parse_args()))
