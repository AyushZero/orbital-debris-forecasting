"""Scenario thresholds with independent inner rate fits for survival calibration."""
import argparse,json,time
import torch
import numpy as np
import pandas as pd
from research.common_weather import ROOT,Path,FIRST,SPAN,MEMBERS,select
from research.cloud_atmosphere import weather
from research.survival_grid import read,predict,NAMES,cache,cohorts,H,FOLDS,thresholds
from research.drag_forcing import extended,daily


def paths(days,lib):
    unique,loc=np.unique(days,return_inverse=True)
    starts=select(unique,lib,weather()[0])-FIRST
    assert np.all(np.diff(np.sort(starts,axis=1),axis=1)>=SPAN)
    assert not np.isin(starts[:,:,None]+FIRST+np.arange(SPAN),lib['invalid']).any()
    return unique,loc,starts


def average(log,starts):
    out=np.empty((len(starts),SPAN,log.shape[1]))
    for i,ix in enumerate(starts):
        out[i]=np.exp(np.stack([log[k:k+SPAN] for k in ix])).mean(0)
    return np.log(out.reshape(-1,log.shape[1]))


def context(c):
    rows=cohorts(c)
    env=extended()
    j,frac=env.index(rows)
    j=j.numpy()
    assert np.array_equal(env.days[j-7],env.days[j]-7)
    torch.testing.assert_close(frac,c.f)
    prior=daily(c.s.numpy(),j-7,env.log.numpy(),env.cos.numpy(),7).mean(1)
    return env.days[j],prior


def run(library,out):
    out.mkdir(parents=True,exist_ok=False)
    c=cache()
    days,prior=context(c)
    with np.load(library/'library.npz') as lib:
        unique,loc,starts=paths(days,lib)
        log=lib['log']
    if not np.isfinite(log).all():
        # Compact the selected windows without filling invalid days.
        used,rev=np.unique(starts,return_inverse=True)
        log=log[(used[:,None]+np.arange(SPAN)).ravel()]
        offsets=rev.reshape(starts.shape)*SPAN
    else:offsets=starts
    np.savez(out/'paths.npz',days=unique,loc=loc,starts=starts,prior=prior,mean_log=average(log,offsets))
    f=read(ROOT/'drag-rates-v3/prefix.csv')
    assert np.array_equal(f.id,c.ids)
    x=f[list(NAMES)].to_numpy()
    x=np.maximum(0,np.where(np.isfinite(x),x,x[:,1:2]))
    outer=f[['dynamic_start','dynamic_end','dynamic_tau']].to_numpy()
    base=ROOT/'survival-grid-v2'
    tic=time.perf_counter()
    for tag in ['outer',*['from_'+a for a in FOLDS]]:
        tab=read(base/(tag+'.csv'))
        k=tab.row.to_numpy()
        assert np.array_equal(c.ids[k],tab.id)
        if tag=='outer':
            z=outer[k]
        else:
            fit=json.loads((base/(tag[5:]+'.json')).read_text())
            assert set(fit['training']).isdisjoint(tab.id)
            z=predict(x[k],fit['weights']).numpy()
        result=[]
        for m in range(MEMBERS):
            cut=thresholds(c.s.numpy()[k],z,c.delta[k,None]+np.array(H),c.f.numpy()[k],
                           offsets[loc[k],m],log,c.dynamic.cos.numpy(),prior=prior[k],check=24)
            result.append(cut)
            print(tag,m,round(time.perf_counter()-tic,2),flush=True)
        np.savez(out/(tag+'.npz'),rows=k,cut=np.stack(result,axis=2))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for name in ['library','out']:cli.add_argument('--'+name,type=Path,required=True)
    run(**vars(cli.parse_args()))
