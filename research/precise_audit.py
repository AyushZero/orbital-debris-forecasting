"""Secondary checks. No fitting. Keep retrospective GP discontinuities out of forecasts."""
import json
from pathlib import Path
from datetime import date
import numpy as np
import pandas as pd
from research.precise_predict import catalogue,center,IDS
from research.precise_full import OFF
from research.precise_fallback import supplemental
from research.precise_score import PRED

SCORE=Path('results/precise-score-v1')


def fallback(out,gp):
    entries=[]
    for panel in ('full','selected'):
        f=pd.read_csv(f'results/precise-{panel}-v1/pairs.csv')
        for (day,j),g in f.groupby(['date','window']):
            clock=center(date.fromisoformat(day))+(2*j-11)*3600
            for lead in (12,24):
                cutoff=clock-lead*3600
                records={}
                for k,s in IDS.items():
                    if s=='S1A':
                        continue
                    latest=max(t for t in gp[k] if t<=cutoff)
                    records[k]=[(gp[k][latest],None)]
                x=supplemental(records,cutoff,clock+OFF,25,epoch_proxy=True)
                candidates={''.join(sorted(IDS[k] for k in a['pair'])):a['km'] for a in x['reviews']}
                for row in g.itertuples():
                    if np.isfinite(getattr(row,'sgp4_'+str(lead))):
                        continue
                    age=max(r['age_h'] for k,r in x['ledger'].items() if IDS[k] in row.pair)
                    entries.append(dict(panel=panel,date=day,window=j,lead=lead,pair=row.pair,
                        truth=row.km,max_age=age,review=candidates.get(row.pair,np.nan)))
    f=pd.DataFrame(entries)
    f.to_csv(out/'supplement.csv',index=False)
    print(f.assign(positive=f.truth<=25,alerts=f.review.notna(),hit=(f.truth<=25)&f.review.notna(),
                   expired=f.max_age>48).groupby(['panel','lead'])[['positive','alerts','hit','expired']].sum())


def diagnose(out,gp):
    a=pd.read_csv(SCORE/'objects.csv')
    lookup={(r['sat'],r['date'],r['lead']):r for r in json.loads((PRED/'ledger.json').read_text()) if r['ok']}
    rows=[]
    for key,q in a.groupby(['sat','date','lead']):
        r=lookup[key]
        track=gp[r['id']]
        ts=sorted(t for t in track if r['origin']<=t<=r['clock'])
        n=np.array([float(track[t][1][52:63]) for t in ts])
        # An abrupt orbital period increase may reflect a maneuver or element artifact.
        delta=np.diff(n)
        step=float(delta.min(initial=0))
        z=q.set_index('model')
        shared=z.loc['shared']
        baseline=z.loc['sgp4']
        row=dict(sat=key[0],date=key[1],lead=key[2],jump=step<-.001,step=step,
                 sgp4=baseline.km,shared=shared.km,paired=shared.km-baseline.km,
                 reversal=np.nan)
        if np.isfinite(shared.proxy):
            row.update(reversal=int((shared.proxy<baseline.proxy)!=(shared.km<baseline.km)),
                       proxy_delta=shared.proxy-baseline.proxy)
        rows.append(row)
    d=pd.DataFrame(rows)
    d.to_csv(out/'paired.csv',index=False)
    swarm=d[d.sat!='S1A'].copy()
    swarm['month']=swarm.date.str[:7]
    checks=[]
    for lead,g in swarm.groupby('lead'):
        for month in g.month.unique():
            v=g[g.month!=month]
            checks.append(dict(h=lead,omit=month,delta=v.paired.median(),
                               wins=(v.paired<0).mean(),mean=v.paired.mean()))
    pd.DataFrame(checks).to_csv(out/'months.csv',index=False)
    print(d[d.sat!='S1A'].groupby(['lead','jump']).agg(n=('sgp4','size'),base=('sgp4','median'),
        shared=('shared','median'),base_mean=('sgp4','mean'),shared_mean=('shared','mean')).round(3))
    print(d[d.sat!='S1A'].groupby('lead').agg(matched=('reversal','count'),flips=('reversal','sum'),
          wins=('paired',lambda v:sum(v<0))))


if __name__=='__main__':
    out=Path('results/precise-audit-v1')
    out.mkdir(exist_ok=False)
    gp=catalogue()
    diagnose(out,gp)
    fallback(out,gp)
