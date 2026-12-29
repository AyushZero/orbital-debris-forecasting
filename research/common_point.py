"""Propagate uninterrupted trajectories with the arithmetic mean atmospheric profile."""
import argparse,json
import numpy as np
import pandas as pd
from research.geometry_study import ROOT,read,cache,cohorts,Path,BASE,clocks,integrate,readout,coefficients
from research.common_weather import SPAN


def run(source,out):
    out.mkdir(parents=True,exist_ok=False)
    c=cache()
    cohorts(c)
    src=ROOT/'geometry-v3'
    p,r,e=[read(src/(k+'.csv')) for k in ['positions','rates','exits']]
    days,inv=clocks([(p,'lead'),(r,'days'),(e,'days')],len(c.ids))
    f=read(ROOT/'drag-rates-v3/prefix.csv')
    z=f[['dynamic_start','dynamic_end','dynamic_tau']].to_numpy()
    with np.load(source/'paths.npz') as data:
        origins=data['days'][data['loc']]
        np.testing.assert_array_equal(origins,np.floor(f.origin/86400))
        y=integrate(c.s.numpy(),z,days,c.f.numpy(),data['loc']*SPAN,data['mean_log'],
                    c.dynamic.cos.numpy(),data['prior'],weather=True)
    def at(table):
        k=table.row.to_numpy()
        assert np.array_equal(c.ids[k],table.id)
        return k,y[k,inv[k,table.slot.to_numpy()]]
    k,u=at(p)
    _,pos,_,valid=readout(c.s[k],p.lead.to_numpy(),u)
    ref=np.empty_like(pos.numpy())
    for (panel,h),g in p.groupby(['panel','h']):
        with np.load(BASE/f'{panel}_{h}d.npz') as b:
            assert np.array_equal(b['ids'],g.id)
            ref[g.index]=b['reference'][:,:3]
    p['analog']=np.where(valid.numpy(),np.linalg.norm(pos.numpy()-ref,axis=1),20000.)
    p['analog_invalid']=~valid.numpy()
    p[['id','row','panel','cloud','h','analog','analog_invalid']].to_csv(out/'positions.csv',index=False,mode='x')
    k,u=at(r)
    t=r.days.to_numpy()
    q,_,_,_=readout(c.s[k],t,u)
    md,wd,*_=coefficients(c.s)
    phase=(q[:,3]+q[:,4]-c.s[k,3]-c.s[k,4]).numpy()-(md[k]+wd[k]).numpy()*1440*t
    r['analog_motion']=(q[:,5]/c.s[k,5]-1).numpy()/(3*t)
    r['analog_phase']=phase/(1.5*c.s[k,5].numpy()*1440*t*t)
    r[['row','h','analog_motion','analog_phase']].to_csv(out/'rates.csv',index=False,mode='x')
    k,u=at(e)
    e['analog']=~np.isfinite(u[:,0])
    e[['row','h','analog']].to_csv(out/'exits.csv',index=False,mode='x')
    stats=[]
    rng=np.random.default_rng(1408)
    for key,g in p.groupby(['panel','cloud','h']):
        panel,cloud,h=key
        rr=r[(r.cloud==cloud)&(r.h==h)&(r.panel==panel)&(r.consistent==1)]
        ee=e[(e.cloud==cloud)&(e.h==h)&(e.panel==panel)]
        if h==180:ix=rng.integers(len(g),size=(1000,len(g)))
        for m in ['analog','combined','geometry','dynamic','shared','regression','sgp4','hindsight']:
            data=dict(panel=panel,cloud=cloud,h=h,model=m,n=len(g),median=g[m].median(),
                      p90=g[m].quantile(.9),invalid=g[m+'_invalid'].sum())
            if h==180:
                diff=np.median(g.analog.to_numpy()[ix],1)-np.median(g[m].to_numpy()[ix],1)
                data['analog_minus_lo'],data['analog_minus_hi']=np.quantile(diff,[.025,.975])
            if m!='sgp4':
                data.update(missed=((ee.status==1)&~ee[m]).sum(),false_exit=((ee.status==0)&ee[m]).sum())
                both=rr[rr.phase_c.notna()&rr.analog_phase.notna()&rr[m+'_phase'].notna()]
                factor=1.5*1440*both.motion*both.days**2/(2*np.pi*(1+3*both.days*both.motion_c))
                data.update(paired=len(both),model_turns=((both[m+'_phase']-both.phase_c)*factor).abs().median(),
                            analog_turns=((both.analog_phase-both.phase_c)*factor).abs().median(),
                            motion_micro=(both[m+'_motion']-both.motion_c).abs().median()*1e6,
                            analog_motion_micro=(both.analog_motion-both.motion_c).abs().median()*1e6)
            stats.append(data)
    a=pd.DataFrame(stats)
    a.to_csv(out/'scores.csv',mode='x',index=False)
    def pick(m):return a[(a.h==180)&(a.model==m)].set_index(['panel','cloud']).sort_index()
    x,b,s=map(pick,['analog','dynamic','sgp4'])
    assert len(x)==8
    gates=dict(median_wins=int((x['median']<b['median']).sum()),nonworse_p90=int((x.p90<=b.p90).sum()),
               failures_ok=bool((x.invalid<=b.invalid).all()),sgp4_wins=int((x['median']<s['median']).sum()))
    (out/'gates.json').write_text(json.dumps(gates,indent=2))
    print(gates)
    print(x[['median','p90','invalid','missed','false_exit']].round(2).to_string())


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for k in ['source','out']:cli.add_argument('--'+k,type=Path,required=True)
    run(**vars(cli.parse_args()))
