"""Starting-rate perturbations and retrospective Cosmos missed/false exit diagnosis."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from research.geometry_study import ROOT,cache,cohorts,read,integrate,readout
from research.native_elements import initial,R


def run(study,out):
    out.mkdir(parents=True,exist_ok=False)
    c=cache()
    rows=cohorts(c)
    f=read(ROOT/'drag-rates-v3/prefix.csv')
    e=read(study/'exits.csv').query("cloud=='cosmos1408' and h==180").copy()
    r=read(study/'rates.csv').query("cloud=='cosmos1408' and consistent==1")
    k=e.row.to_numpy()
    assert np.array_equal(e.id,c.ids[k]) and np.array_equal(e.id,f.id.to_numpy()[k])
    z=f[['dynamic_start','dynamic_end','dynamic_tau']].to_numpy()[k]
    e['group']=np.select([e.status<0,(e.status==0)&e.geometry,e.status==0,e.geometry],
                         ['unknown','false_exit','correct_later','hit'],default='miss')
    e['hp_initial']=R*(c.s[k,6].numpy()*(1-c.s[k,2].numpy())-1)
    e['start']=z[:,0]
    e['end']=z[:,1]
    e['shared_start']=f.shared_start.to_numpy()[k]
    # Day 180 refers to the nominal issue clock. GP diagnostics below refer
    # to actual matched element epochs and never enter the integrator.
    for h in [7,30,90,180]:
        g=r[r.h==h].set_index('row').reindex(k)
        use=np.flatnonzero(g.days.notna())
        obs=initial([rows[k[i]]['targets'][str(h)][1] for i in use])
        hp=R*(obs[:,6]*(1-obs[:,2])-1).numpy()
        e.loc[e.index[use],f'gp_hp_{h}']=hp
        e[f'ratio_{h}']=(g.geometry_motion/g.motion_c.where(g.motion_c>0)).to_numpy()
        e[f'delta_c_{h}']=(g.geometry_motion-g.motion_c).to_numpy()*1e6
    days=e.days.to_numpy()
    for name in ['repeat','start_low','start_high','both_low','both_high','shared_initial']:
        trial=z.copy()
        if name=='shared_initial':trial[:,0]=e.shared_start
        elif name!='repeat':
            trial[:,:2 if name.startswith('both') else 1]*=.9 if name.endswith('low') else 1.1
        y=integrate(c.s.numpy()[k],trial,days[:,None],c.f.numpy()[k],c.loc.numpy()[k]*185,
                    c.dynamic.log.numpy(),c.dynamic.cos.numpy(),np.ones(len(k)))[:,0]
        e[name]=~np.isfinite(y[:,0])
        if name=='repeat':
            assert np.array_equal(e[name],e.geometry)
            e['hp_predicted']=R*(c.s[k,6].numpy()*np.exp(-y[:,0])*(1-y[:,1])-1)
        print(name,[(p,int((a[name]&(a.status==0)).sum()),int((~a[name]&(a.status==1)).sum()))
                    for p,a in e.groupby('panel')],flush=True)
    e.to_csv(out/'objects.csv',mode='x',index=False)
    e.groupby(['panel','group']).agg({'id':'size','start':'median','end':'median','hp_initial':'median',
        **{n:['median','count'] for n in e if n.startswith(('gp_hp_','ratio_','delta_c_'))},
        **{n:'sum' for n in ['start_low','start_high','both_low','both_high','shared_initial','hindsight']}
        }).to_csv(out/'groups.csv',mode='x')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for name in ['study','out']:cli.add_argument('--'+name,type=Path,required=True)
    run(**vars(cli.parse_args()))
