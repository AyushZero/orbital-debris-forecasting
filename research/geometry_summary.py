"""Counterfactual geometry comparisons. Keep whole-cohort and paired quantities separate."""
import argparse,json
from pathlib import Path
import numpy as np
import pandas as pd
from research.geometry_study import read,ARMS
from research.cloud_count_bounds import bounds

KEY=['panel','cloud','h']
METHODS=['shared','regression','dynamic','projected',*ARMS]


def run(study,out):
    out.mkdir(parents=True,exist_ok=False)
    p,r,e=[read(study/(k+'.csv')) for k in ('positions','rates','exits')]
    for data,count in [(p,38503),(r,38503),(e,25365)]:
        assert len(data)==count and not data.duplicated(['row','h']).any()
    assert set(zip(p.row,p.h))==set(zip(r.row,r.h))
    both=~(p.geometry_invalid|p.fine_invalid)
    distances=np.linalg.norm(p.loc[both,['geometry_'+k for k in 'xyz']].values-
                             p.loc[both,['fine_'+k for k in 'xyz']].values,axis=1)
    checks=dict(grid_exit=int((e.geometry!=e.fine).sum()),grid_invalid=int((p.geometry_invalid!=p.fine_invalid).sum()),
                grid_km_p50_p95_p99_max=np.percentile(distances,[50,95,99,100]).tolist())
    survival=[]
    for key,g in e.groupby(KEY):
        for m in METHODS:
            a=int((g.status==1).sum())
            b=int((g.status==0).sum())
            x=g[m].to_numpy(bool)
            hit=int((x&(g.status==1)).sum())
            false=int((x&(g.status==0)).sum())
            n=len(g)
            unknown=n-a-b
            survival.append(dict(**dict(zip(KEY,key)),model=m,n=n,earlier=a,later=b,unknown=unknown,
                crossed=int(x.sum()),missed=a-hit,false_exit=false,matched_exit=int((x&g.matched).sum()),
                **bounds(n,a,b,unknown,int(x.sum()),hit,false)))
    pos=[]
    rng=np.random.default_rng(148)
    for key,g in p.groupby(KEY):
        for m in METHODS+['sgp4']:
            err=g[m].to_numpy()
            invalid=g[m+'_invalid'].to_numpy(bool)
            assert np.isfinite(err).all() and np.all(err[invalid]==20000)
            ok=~(invalid|g.geometry_invalid.to_numpy())
            record=dict(**dict(zip(KEY,key)),model=m,n=len(g),invalid=int(invalid.sum()),
                median=np.median(err),p90=np.quantile(err,.9),paired_n=int(ok.sum()),
                paired_median=np.median(err[ok]),paired_geometry_median=np.median(g.geometry[ok]),
                geometry_wins=(g.geometry<err).mean())
            if key[-1]==180 and m in ['dynamic','sgp4','control','shared']:
                ix=rng.integers(len(g),size=(1000,len(g)))
                diff=np.median(g.geometry.to_numpy()[ix],1)-np.median(err[ix],1)
                record['geometry_minus_model_lo'],record['geometry_minus_model_hi']=np.quantile(diff,[.025,.975])
            pos.append(record)
    rate=[]
    for key,g in r.groupby(KEY):
        n0=g.motion/(1+3*g.days*g.motion_c)
        factor=1.5*n0*1440*g.days**2/(2*np.pi)
        for m in METHODS:
            for field in ['motion','phase']:
                ref=g[field+'_c']
                values=g[m+'_'+field]
                truth=(g.consistent==1)&np.isfinite(ref)
                ok=truth&np.isfinite(values)&np.isfinite(g['geometry_'+field])
                delta=values[ok]-ref[ok]
                primary=g['geometry_'+field][ok]-ref[ok]
                positive=ok&(ref>0)
                row=dict(**dict(zip(KEY,key)),field=field,model=m,matched=len(g),usable=int(truth.sum()),
                         unavailable=int((truth&~np.isfinite(values)).sum()),paired=int(ok.sum()),
                         paired_abs_micro=np.median(abs(delta))*1e6,geometry_abs_micro=np.median(abs(primary))*1e6,
                         paired_ratio=(values[positive]/ref[positive]).median())
                if field=='phase':
                    row.update(paired_abs_turns=np.median(abs(delta*factor[ok])),
                               geometry_abs_turns=np.median(abs(primary*factor[ok])),
                               within_quarter=int((truth&((values-ref)*factor).abs().lt(.25)).sum()))
                rate.append(row)
    positions=pd.DataFrame(pos)
    exits=pd.DataFrame(survival)
    for name,d in [('positions',positions),('rates',pd.DataFrame(rate)),('survival',exits)]:
        d.to_csv(out/(name+'.csv'),mode='x',index=False)
    def pick(d,m):
        return d[(d.model==m)&(d.h==180)].set_index(KEY).sort_index()
    a,b,sg=[pick(positions,m) for m in ['geometry','dynamic','sgp4']]
    sel=a.index.get_level_values('cloud')=='cosmos1408'
    ag,bg=[pick(exits,m).loc[sel] for m in ['geometry','dynamic']]
    assert len(a)==8 and len(ag)==2
    checks.update(better_medians=int((a['median']<b['median']).sum()),
                  beats_sgp4=int((a['median']<sg['median']).sum()),
                  nonworse_p90=int((a.p90<=b.p90).sum()),
                  cosmos_better_sgp4=int((a['median'][sel]<sg['median'][sel]).sum()),
                  fewer_misses=bool((ag.missed<bg.missed).all()),
                  false_exit_ok=bool((ag.false_exit<=bg.false_exit).all()),
                  invalid_ok=bool((a.invalid<=b.invalid).all()))
    (out/'checks.json').write_text(json.dumps(checks,indent=2))
    print(checks)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for name in ['study','out']:cli.add_argument('--'+name,type=Path,required=True)
    run(**vars(cli.parse_args()))
