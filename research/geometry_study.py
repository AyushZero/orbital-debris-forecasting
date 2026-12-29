"""Fixed cross-fitted development comparison. Never update an orbit after issue."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from research.decay_audit import cache,cohorts,BASE
from research.drag_forcing import daily,extended
from research.geometry_drag import integrate,readout,coefficients

ROOT=Path('results')
ARMS={'control':(False,False,2),'geometry':(True,False,2),
      'weather':(False,True,2),'combined':(True,True,2),
      'fine':(True,False,4),'hindsight':(True,True,2)}


def read(path):return pd.read_csv(path,dtype={'id':str})


def clocks(tables,n):
    # Freeze row indices. Reference clocks, actual GP label clocks and nominal
    # survival clocks may all differ. Missing epochs do not request readouts.
    queries=[]
    for table,col in tables:
        if table.duplicated(['h','row']).any():raise ValueError('Duplicate query')
        index=pd.Series(-1,index=table.index,dtype=int)
        for h,g in table.groupby('h'):
            vec=np.full(n,.001)
            vec[g.row.to_numpy()]=g[col]
            index.loc[g.index]=len(queries)
            queries.append(vec)
        assert (index>=0).all()
        table['slot']=index
    raw=np.stack(queries,axis=1)
    order=raw.argsort(axis=1)
    return np.take_along_axis(raw,order,axis=1),order.argsort(axis=1)


def evaluate(c,out):
    rows=cohorts(c)
    f=read(ROOT/'drag-rates-v3/prefix.csv')
    src=ROOT/'drag-forcing-v2'
    pos=read(src/'fixed.csv')
    rates=read(src/'rates.csv')
    exits=read(src/'exits.csv')
    assert np.array_equal(f.id,c.ids) and np.array_equal(f.panel=='sync',c.sync)
    for frame in (pos,rates,exits):
        k=frame.row.to_numpy()
        assert np.array_equal(c.ids[k],frame.id) and np.array_equal(c.sync[k],frame.panel=='sync')
    exits['days']=c.delta[exits.row.to_numpy()]+exits.h
    days,inv=clocks([(pos,'lead'),(rates,'days'),(exits,'days')],len(f))
    z=f[['dynamic_start','dynamic_end','dynamic_tau']].to_numpy()
    env=extended()
    j,frac=env.index(rows)
    j,frac=j.numpy(),frac.numpy()
    s=c.s.numpy()
    cos=env.cos.numpy()
    assert np.array_equal(env.days[j-7],env.days[j]-7)
    np.testing.assert_allclose(env.days[j]+frac,f.origin/86400,atol=1e-9,rtol=0)
    prior=daily(s,j-7,env.log.numpy(),cos,7).mean(1)
    ref=np.empty((len(pos),3))
    for (panel,h),q in pos.groupby(['panel','h']):
        with np.load(BASE/f'{panel}_{h}d.npz') as b:
            assert np.array_equal(q.id,b['ids'])
            ref[q.index]=b['reference'][:,:3]
    md,wd,*_=coefficients(c.s)
    for name,(feedback,weather,steps) in ARMS.items():
        starts,logs=(j,env.log.numpy()) if name=='hindsight' else (c.loc.numpy()*185,c.dynamic.log.numpy())
        assert np.all(days[:,-1]+frac<=184)
        y=integrate(s,z,days,frac,starts,logs,cos,prior,feedback=feedback,weather=weather,substeps=steps)
        assert not (np.diff(np.isfinite(y[:,:,0]).astype(int),axis=1)>0).any()
        def at(table):
            k=table.row.to_numpy()
            return k,y[k,inv[k,table.slot.to_numpy()]]
        k,u=at(pos)
        q,p,_,good=readout(c.s[k],pos.lead.to_numpy(),u)
        pos[name]=np.where(good.numpy(),np.linalg.norm(p.numpy()-ref,axis=1),20000.)
        pos[name+'_invalid']=~good.numpy()
        if name in ('geometry','fine'):
            for i,axis in enumerate('xyz'):pos[name+'_'+axis]=p[:,i].numpy()
        k,u=at(rates)
        t=rates.days.to_numpy()
        q,_,_,_=readout(c.s[k],t,u)
        change=(q[:,5]/c.s[k,5]-1).numpy()
        phase=(q[:,3]+q[:,4]-c.s[k,3]-c.s[k,4]).numpy()-(md[k]+wd[k]).numpy()*1440*t
        rates[name+'_motion']=change/(3*t)
        rates[name+'_phase']=phase/(1.5*c.s[k,5].numpy()*1440*t*t)
        k,u=at(exits)
        exits[name]=~np.isfinite(u[:,0])
        g=exits.query("cloud=='cosmos1408' and h==180")
        print(name,'Cosmos 180 misses/false',[(int((~a[name]&(a.status==1)).sum()),
              int((a[name]&(a.status==0)).sum())) for _,a in g.groupby('panel')],flush=True)
    for label,frame in [('positions',pos),('rates',rates),('exits',exits)]:
        frame.drop(columns='slot').to_csv(out/(label+'.csv'),index=False,mode='x')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    out=cli.parse_args().out
    out.mkdir(parents=True,exist_ok=False)
    evaluate(cache(),out)
