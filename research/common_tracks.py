"""Independent calendar check using measured densities with no MSIS scaling."""
import argparse
from pathlib import Path
from itertools import chain
import numpy as np
import pandas as pd
from research.cloud_calibration import observations as lower
from research.cloud_alt_data import observations as upper
from research.common_evidence import TRACKS,ROOT


def change(frame,day):
    early=frame[(frame.day>=day-7)&(frame.day<day)]
    late=frame[(frame.day>=day)&(frame.day<day+7)]
    if early.empty or late.empty:return np.nan
    return late.log_measured.mean()-early.log_measured.mean()


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    rows=[]
    for source,day,sec,lon,lat,h,rho in chain(lower(),upper()):
        keep=np.where((sec>=0)&(sec<86400)&(rho>0)&(rho<1e-8)&(h>200)&(h<650)&
                      (abs(lat)<=90)&(abs(lon)<=360))[0]
        if len(keep)<80 or np.ptp(sec[keep])<18*3600:continue
        k=keep[np.linspace(0,len(keep)-1,128,dtype=int)] if len(keep)>128 else keep
        rows.append(dict(source=source,day=day,log_measured=np.median(np.log(rho[k])),h=np.median(h[k])))
    original=pd.concat([pd.read_csv(ROOT/f'cloud-{tag}-v1/daily.csv') for tag in ('alt','cal')])
    data=pd.DataFrame(rows).merge(original,on=['source','day'],validate='1:1')
    assert len(data)==len(rows)==len(original)
    np.testing.assert_allclose(data.h,data.height)
    data.to_csv(out/'daily.csv',index=False,mode='x')
    week=pd.read_csv(ROOT/'common-evidence-v1/weekly.csv')
    summary=[]
    for family,g in week[week.band=='all'].groupby('family'):
        for source in TRACKS[family]:
            sub=data[data.source==source]
            q=g[['day','center']].copy()
            q['direct']=[change(sub,t) for t in q.day]
            q['lag']=[change(sub,t-28) for t in q.day]
            q=q.dropna()
            summary.append(dict(source=source,family=family,weeks=len(q),
                corr=q.center.corr(q.direct,method='spearman'),lag=q.center.corr(q.lag,method='spearman')))
    df=pd.DataFrame(summary)
    print(df.round(3).to_string(index=False))
    df.to_csv(out/'check.csv',mode='x',index=False)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    run(cli.parse_args().out)
