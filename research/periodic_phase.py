"""Attribute shared minus regression mean anomaly differences without outcome tuning."""
import argparse
from itertools import permutations
from pathlib import Path
import json
from types import SimpleNamespace
import pandas as pd
import numpy as np
import torch
from research.periodic_replay import histories,select,BASE,inputs,parameters,event,H,POLICIES,evolve
from research.cloud_memory import moments


def decompose(s,d,shared,regression):
    # Integrate each hybrid exactly. Average marginal changes over all six orders.
    def phase(z):
        return torch.rad2deg(3*1440*s[:,5]*moments(z,d)[1])
    parts=torch.zeros_like(shared)
    for order in permutations(range(3)):
        z=regression.clone()
        before=phase(z)
        for j in order:
            z[:,j]=shared[:,j]
            after=phase(z)
            parts[:,j]+=(after-before)/6
            before=after
    torch.testing.assert_close(parts.sum(1),phase(shared)-phase(regression))
    return parts.numpy()


@torch.no_grad()
def run(source,out):
    torch.set_num_threads(1)
    out.mkdir(parents=True,exist_ok=False)
    groups={p:json.loads((BASE/(p+'.json')).read_text()) for p in ('original','sync')}
    tracks,_=histories(groups)
    tables=[]
    for panel,rows in groups.items():
        lookup={r['id']:r for r in rows}
        for h in H:
            q=pd.read_csv(source/f'{panel}_{h}.csv',dtype={'id':str})
            with np.load(BASE/f'{panel}_{h}d.npz') as b:
                for policy in ['fixed','weekly']:
                    g=q[q.policy==policy].copy().reset_index(drop=True)
                    assert np.array_equal(b['ids'],g.id)
                    records=[select(lookup[k],tracks.get(k,([],{})),h,*POLICIES[policy])[0] for k in g.id]
                    s,_,anchors=inputs(records)
                    c=SimpleNamespace(s=s,ids=g.id.to_numpy(),family=g.cloud.map(event).to_numpy())
                    z=parameters(records,c)
                    d=s.new_tensor(g.lead.to_numpy())
                    for name,v in z.items():
                        p,_,ok=evolve(s,d,v)
                        errors=np.where(ok.numpy(),np.linalg.norm(p.numpy()-b['reference'][:,:3],axis=1),20000.)
                        np.testing.assert_allclose(errors,g[name],atol=.001,rtol=0)
                    parts=decompose(s,d,**z)
                    neutral=z['shared'].clone()
                    neutral[:,0]=anchors[:,0]
                    p,_,ok=evolve(s,d,neutral)
                    g['neutral']=np.where(ok.numpy(),np.linalg.norm(p.numpy()-b['reference'][:,:3],axis=1),20000.)
                    g['neutral_invalid']=~ok.numpy()
                    g[['panel','cloud','id','h','shared','sgp4','regression','neutral','neutral_invalid']].to_csv(
                        out/f'{panel}_{h}_{policy}.csv',mode='x',index=False)
                    for cloud,sub in g.groupby('cloud'):
                        a=parts[sub.index]
                        mag=np.abs(a).sum(0)
                        row=dict(panel=panel,h=h,policy=policy,cloud=cloud,n=len(sub),
                                 shared_signed=sub.shared_angle.median(),regression_signed=sub.regression_angle.median(),
                                 sgp4_signed=sub.sgp4_angle.median(),delta_median=np.median(a.sum(1)))
                        for m in ['shared','sgp4','regression','neutral']:
                            row[m+'_median_km']=sub[m].median()
                            row[m+'_p90_km']=sub[m].quantile(.9)
                            row[m+'_invalid']=sub[m+'_invalid'].sum()
                        for j,label in enumerate(['initial','equilibrium','tau']):
                            row[label+'_median']=np.median(a[:,j])
                            row[label+'_abs_median']=np.median(abs(a[:,j]))
                            row[label+'_fraction']=mag[j]/mag.sum()
                        tables.append(row)
    df=pd.DataFrame(tables)
    df.to_csv(out/'parts.csv',index=False,mode='x')
    primary=df.query("h==180 and policy=='weekly' and cloud=='cosmos1408'")
    fixed=df.query("h==180 and policy=='fixed'")
    def passes(sub,model):
        return bool(all((sub['neutral_'+k]<=sub[model+'_'+k]).all() for k in
                        ['median_km','p90_km','invalid']))
    gates=dict(weekly_shared=passes(primary,'shared'),weekly_sgp4=passes(primary,'sgp4'),
               fixed_shared=passes(fixed,'shared'))
    (out/'neutral_gates.json').write_text(json.dumps(gates,indent=2))
    print(df.query("cloud=='cosmos1408'")[['panel','h','policy','delta_median','initial_median',
        'equilibrium_median','tau_median','initial_fraction','equilibrium_fraction']].round(4).to_string(index=False))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--source',type=Path,required=True)
    cli.add_argument('--out',type=Path,required=True)
    run(**vars(cli.parse_args()))
