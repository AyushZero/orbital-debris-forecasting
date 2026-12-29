"""Refine only the numerically sensitive tails, without changing primary scores."""
import argparse
from pathlib import Path
import numpy as np
from research.geometry_study import ROOT,read,cache,integrate,readout


def run(study,out):
    out.mkdir(parents=True,exist_ok=False)
    p=read(study/'positions.csv')
    coarse=p[['geometry_'+k for k in 'xyz']].to_numpy()
    fine=p[['fine_'+k for k in 'xyz']].to_numpy()
    delta=np.linalg.norm(fine-coarse,axis=1)
    mask=delta>.1
    rows=p.loc[mask,['id','panel','cloud','row','h','lead']].copy()
    rows['half_to_quarter_km']=delta[mask]
    if not rows.empty:
        c=cache()
        k=rows.row.to_numpy()
        assert np.array_equal(c.ids[k],rows.id)
        z=read(ROOT/'drag-rates-v3/prefix.csv')[['dynamic_start','dynamic_end','dynamic_tau']].to_numpy()[k]
        d=rows.lead.to_numpy()
        prev=fine[mask]
        for n in [8,16,32,64]:
            y=integrate(c.s.numpy()[k],z,d[:,None],c.f.numpy()[k],c.loc.numpy()[k]*185,
                        c.dynamic.log.numpy(),c.dynamic.cos.numpy(),np.ones(len(k)),substeps=n)
            _,pos,_,good=readout(c.s[k],d,y[:,0])
            assert good.all()
            rows[f'delta_{n}_km']=np.linalg.norm(pos.numpy()-prev,axis=1)
            prev=pos.numpy()
        rows['coarse_to_64_km']=np.linalg.norm(coarse[mask]-prev,axis=1)
    rows.to_csv(out/'refinement.csv',index=False,mode='x')
    print(rows.filter(regex='_km$').agg(['median','max']).to_string())


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for name in ['study','out']:cli.add_argument('--'+name,type=Path,required=True)
    run(**vars(cli.parse_args()))
