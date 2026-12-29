"""Transfer check against sampled independent track residuals at matching heights."""
import argparse
import numpy as np
import pandas as pd
from research.common_weather import ROOT,Path,SPAN
from research.common_evidence import TRACKS
from research.geometry_study import read,cache,extended,cohorts


def at_height(log,h):
    k=(h-100)/25.
    i=np.floor(k).astype(int)
    if i.min()<0 or i.max()+1>=log.shape[-1]:raise ValueError('Unsupported height')
    j=np.arange(len(h))
    return log[j,i]+(k-i)*(log[j,i+1]-log[j,i])


def run(source,out):
    out.mkdir(parents=True,exist_ok=False)
    c=cache()
    rows=cohorts(c)
    env=extended()
    j=env.index(rows)[0].numpy()
    p=read(ROOT/'drag-rates-v3/prefix.csv')
    tracks=read(ROOT/'common-tracks-v1/daily.csv')
    with np.load(source/'paths.npz') as paths:
        origins=paths['days'][paths['loc']]
        np.testing.assert_array_equal(origins,env.days[j])
        forecast=paths['mean_log'].reshape(-1,SPAN,41)
        loc=paths['loc']
    records=[]
    with np.load(ROOT/'decay-weather-v1/weather.npz') as archive:
        nasa=archive['log']
        place=archive['loc']
    for (family,panel,day),g in p.assign(day=origins).groupby(['family','panel','day']):
        i=g.index[0]
        for track in TRACKS[family]:
            for horizon in [30,90,180]:
                q=tracks[(tracks.source==track)&(tracks.day>=day)&(tracks.day<day+horizon)]
                if len(q)<horizon/6 or q.day.min()>day+7 or q.day.max()<day+horizon-8:continue
                t=q.day.to_numpy()-day
                heights=q.height.to_numpy()
                actual=env.log.numpy()[j[i]+t]
                assert np.array_equal(env.days[j[i]+t],q.day)
                ref=at_height(actual,heights)+q.log_ratio.to_numpy()
                # Daily local density residual transferred to orbit-average density at observed altitude.
                expected=np.log(np.exp(ref).mean())
                flat=c.old.log[c.loc[i]].numpy()
                variants=dict(analog=forecast[loc[i],t],projected=c.dynamic.log.numpy()[185*int(c.loc[i])+t],
                              flat=np.broadcast_to(flat,actual.shape),msafe=nasa[place[i]+t],realized=actual)
                record=dict(panel=panel,family=family,day=day,track=track,h=horizon,n=len(q),prefixes=len(g))
                for m,v in variants.items():
                    est=at_height(v,heights)
                    record[m]=np.log(np.exp(est).mean())-expected
                records.append(record)
    df=pd.DataFrame(records)
    df.to_csv(out/'exposures.csv',mode='x',index=False)
    names=['analog','projected','flat','msafe','realized']
    df[names]=df[names].abs()
    summary=df.groupby(['panel','family','track','h'])[names].mean().join(
        df.groupby(['panel','family','track','h']).size().rename('dates')).reset_index()
    summary.to_csv(out/'scores.csv',index=False,mode='x')
    print(summary.query('h==180').round(3).to_string(index=False))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for k in ['source','out']:cli.add_argument('--'+k,type=Path,required=True)
    run(**vars(cli.parse_args()))
