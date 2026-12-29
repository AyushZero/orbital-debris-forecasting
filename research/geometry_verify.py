"""Replay the geometry-only benchmark from GP prefixes, with no target or weather cache."""
import argparse,json
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from research.geometry_drag import integrate,readout
from research.drag_rates import prefix_parameters
from research.decay_watch import History,history_profiles
from research.decay_audit import BASE


def forecast(rows,lead_days,source,*,substeps=2):
    """Experimental geometry benchmark. Days after issue. Returns TEME km, km/s, validity."""
    lead=np.broadcast_to(np.asarray(lead_days,dtype=float),(len(rows),))
    if not np.all((lead>0)&(lead<=181)):raise ValueError('Invalid lead')
    s,z=prefix_parameters(rows,source)
    env=History(rows)
    j,frac=env.index(rows)
    days,loc=torch.unique(j,return_inverse=True)
    log=history_profiles(env.log[days[:,None]+torch.arange(-26,1)]).flatten(0,1)
    d=lead+np.array([(r['issue']-r['times'][-1])/86400 for r in rows])
    y=integrate(s.numpy(),z.numpy(),d[:,None],frac.numpy(),loc.numpy()*185,log.numpy(),
                env.cos.numpy(),np.ones(len(rows)),substeps=substeps)
    return readout(s,d,y[:,0])[1:]


def run(study,out):
    torch.set_num_threads(1)
    out.mkdir(parents=True,exist_ok=False)
    scores=pd.read_csv(study/'positions.csv',dtype={'id':str})
    records=[]
    for panel in ('original','sync'):
        rows=json.loads((BASE/(panel+'.json')).read_text())
        lookup={r['id']:{k:r[k] for k in ['id','cloud','times','history','issue']} for r in rows}
        with np.load(BASE/f'{panel}_180d.npz') as b:
            q=scores[(scores.panel==panel)&(scores.h==180)]
            assert np.array_equal(q.id,b['ids'])
            inputs=[lookup[k] for k in q.id]
            lead=(b['times']-np.array([r['issue'] for r in inputs]))/86400
            p,v,ok=forecast(inputs,lead,'results/drag-rates-v3')
            error=np.where(ok.numpy(),np.linalg.norm(p.numpy()-b['reference'][:,:3],axis=1),20000.)
            np.testing.assert_allclose(error,q.geometry,atol=.001,rtol=0)
            records.append(dict(panel=panel,n=len(inputs),max_difference_km=max(abs(error-q.geometry))))
    print(records)
    pd.DataFrame(records).to_csv(out/'replay.csv',index=False,mode='x')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for name in ['study','out']:cli.add_argument('--'+name,type=Path,required=True)
    run(**vars(cli.parse_args()))
