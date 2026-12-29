"""Matched denominators, nominal cutoff sensitivity and promotion gates."""
import argparse
from pathlib import Path
import json
import numpy as np
import pandas as pd
from research.decay_audit import FOLDS,H,counts

KEY=['panel','id','h']
ROOT=Path('results')
PHYS=ROOT/'decay-physics-v1'
WEATHER=ROOT/'decay-weather-v1'


def read(path):
    return pd.read_csv(path,dtype={'id':str})


def join(a,b,columns):
    merged=a.merge(b[KEY+columns],on=KEY,validate='1:1')
    assert len(merged)==len(a)==len(b)
    return merged


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    d=read(ROOT/'decay-audit-v3/objects.csv')
    prior=ROOT/'decay-audit-v2/objects.csv'
    if prior.exists():
        pd.testing.assert_frame_equal(d,read(prior))
    for root,fields in [(PHYS,['baseline','factor','instant','flat','oracle_rate','oracle_factor','fine','baseline_fine']),
                        (WEATHER,['msafe','msafe_factor'])]:
        b=pd.concat([read(root/f'{fold}_{h}.csv') for fold in FOLDS for h in H])
        d=join(d,b,fields)
    d=join(d,read(ROOT/'decay-watch-v1/watch.csv'),['sensitive','absolute','relative'])
    assert (d.baseline==d.decay).all() and (d.absolute==d.baseline_fine).all() and (d.relative==d.fine).all()
    paired=[]
    positions=[]
    warnings=[]
    for (panel,cloud,h),g in d.groupby(['panel','cloud','h']):
        meta=dict(panel=panel,cloud=cloud,h=int(h))
        ok=g.gp_error.isin([0,6])&~g.bad_fit
        for label,take in [('paired',ok),('consistent',ok&~g.mixed_launch)]:
            for m in ['shared','regression','fitted','sgp4','baseline','factor','msafe','msafe_factor']:
                paired.append(dict(**meta,subset=label,model=m,excluded=int((~take).sum()),**counts(g[take],m)))
        for label,take in [('all',g.h==h),('common',g.common),('unique',~g.common),
                           ('matched',g.matched),('unmatched',~g.matched),
                           *[(f'band{i}',g.band==i) for i in range(4)]]:
            q=g[take]
            if q.empty:continue
            for m in ['baseline','factor','oracle_rate','oracle_factor','msafe','msafe_factor']:
                paired.append(dict(**meta,subset=label,model=m,excluded=0,**counts(q,m)))
        for label,mask in [('both',g.absolute&g.relative),('neither',~(g.absolute|g.relative)),
                           ('relative_only',g.relative&~g.absolute),('absolute_only',g.absolute&~g.relative)]:
            q=g[mask]
            warnings.append(dict(**meta,state=label,n=len(q),earlier=int((q.status==1).sum()),
                                 later=int((q.status==0).sum()),unknown=int((q.status<0).sum()),
                                 matched=int(q.matched.sum())))
        # Stress test only. Nominal threshold vs nearby reference epochs.
        q=g[g.matched]
        if q.empty:continue
        for m in ['shared','regression','sgp4']:
            err=q[m+'_km'].to_numpy()
            assert np.isfinite(err).all()
            for cutoff in ['none','baseline','factor','msafe_factor']:
                mask=np.zeros(len(q),bool) if cutoff=='none' else q[cutoff].to_numpy()
                loss=np.where(mask,20000.,err)
                positions.append(dict(**meta,model=m,cutoff=cutoff,n=len(q),masked=int(mask.sum()),
                        earlier=int((q.status==1).sum()),median=np.median(loss),mean=loss.mean(),
                        mean_change=(loss-err).mean(),p90=np.percentile(loss,90)))
    cal=read(PHYS/'same_endpoint.csv')
    orig=d.query("panel=='original' and cloud=='cosmos1408' and h==180")
    p=cal.merge(orig[['id','status','issue','matched','conflict','baseline_fine','fine']],on='id',
                validate='1:1',suffixes=('','_original'))
    assert len(p)==len(cal)
    np.testing.assert_allclose(p.issue+p.lead,p.issue_original+180,atol=1e-8,rtol=0)
    calendar={m:counts(p,m) for m in ['baseline_fine','fine','baseline','factor']}
    calendar['median_lead']=float(p.lead.median())
    print('Same endpoint',[(m,v['missed'],v['false_exit']) for m,v in calendar.items() if isinstance(v,dict)])
    def error(q,m):
        r=counts(q,m)
        return r['missed']+r['false_exit']
    other=d[d.cloud!='cosmos1408']
    gates={}
    for m in ['baseline','factor','msafe','msafe_factor']:
        other_errors=error(other,m)
        passed=other_errors<=error(other,'baseline')
        panel_pass={}
        for panel in ['original','sync']:
            q=d[(d.cloud=='cosmos1408')&(d.panel==panel)&(d.h==180)]
            a,b=counts(q,'baseline'),counts(q,m)
            panel_pass[panel]=b['missed']<a['missed'] and b['false_exit']<=a['false_exit']
        gates[m]=dict(other_errors=other_errors,panel_pass=panel_pass,passes=passed and all(panel_pass.values()))
    grid={m:int((d[m]!=d[f]).sum()) for m,f in [('baseline','baseline_fine'),('factor','fine')]}
    print(gates,grid)
    for name,rows in [('comparison',paired),('warnings',warnings),('position_stress',positions)]:
        pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,mode='x')
    (out/'checks.json').write_text(json.dumps(dict(gates=gates,grid=grid,calendar=calendar),indent=2))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    run(cli.parse_args().out)
