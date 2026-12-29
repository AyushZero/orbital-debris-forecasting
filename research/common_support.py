"""Retrospective library coverage and weather mismatch audit. No new selection."""
import argparse
import numpy as np
import pandas as pd
from research.common_grid import context,cache,read,ROOT,Path,SPAN,FIRST,weather
from research.common_weather import descriptors,season
from research.cloud_atmosphere import profiles
from research.drag_forcing import extended


def run(source,library,out):
    out.mkdir(parents=True,exist_ok=False)
    c=cache()
    with np.load(source/'paths.npz') as a:
        starts,loc,days,avg=a['starts'],a['loc'],a['days'],a['mean_log'].reshape(-1,SPAN,41)
    f=read(ROOT/'drag-rates-v3/prefix.csv')
    assert np.array_equal(days[loc],np.floor(f.origin.to_numpy()/86400))
    with np.load(library/'library.npz') as a:
        log=a['log']
        assert np.isin(starts+FIRST,a['index']).all()
        assert np.all(np.diff(np.sort(starts,axis=1),axis=1)>=SPAN)
        sampled=np.unique(starts)[::35]
        np.testing.assert_allclose(profiles(sampled+FIRST)[0],log[sampled],rtol=0,atol=1e-9)
        annual=a['season']
        lib=a['features']
    env=extended()
    w=weather()[0]
    features=descriptors(days,w)
    calendar=season(days)
    by_origin=[]
    for j,day in enumerate(days):
        i=np.flatnonzero(loc==j)[0]
        g=abs(annual-calendar[j])
        eligible=lib[np.minimum(g,366-g)<=30]
        baseline=np.exp(features[j,2])
        analog=starts[j]+FIRST
        reference=np.exp(log[starts[j,None,:]+np.arange(180)[:,None],14]).mean(0)
        k=np.searchsorted(env.days,day)
        assert env.days[k+179]==day+179
        actual=np.exp(env.log.numpy()[k:k+180,14]).mean()
        predicted=np.exp(avg[j,:180,14]).mean()
        np.testing.assert_allclose(predicted/reference.mean(),1,rtol=1e-12)
        orig=np.exp(c.dynamic.log.numpy()[185*int(c.loc[i]):185*int(c.loc[i])+180,14]).mean()
        by_origin.append(dict(day=day,issue_flux=baseline,matched_flux=np.exp(descriptors(analog,w)[:,2]).mean(),
                    lower_flux=np.exp(eligible[:,2].min()),below=features[j,2]<eligible[:,2].min(),
                    ap27=np.expm1(features[j,5]),matched_ap27=np.expm1(descriptors(analog,w)[:,5]).mean(),
                    ratio=predicted/actual,projection=orig/actual,bracket=reference.min()<=actual<=reference.max()))
    audit=pd.DataFrame(by_origin)
    frame=f.assign(day=days[loc])[['day','family','panel']].drop_duplicates().merge(audit,on='day')
    frame.to_csv(out/'dates.csv',index=False,mode='x')
    summary=frame.groupby(['family','panel']).mean(numeric_only=True).drop(columns='day')
    summary.to_csv(out/'support.csv',mode='x')
    print(summary.round(3).to_string())


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for k in ['library','source','out']:cli.add_argument('--'+k,type=Path,required=True)
    run(**vars(cli.parse_args()))
