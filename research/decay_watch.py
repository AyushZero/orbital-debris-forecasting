"""Experimental sensitivity of mean-perigee crossings. Never suppress a position."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from sgp4.api import Satrec,WGS72
from research.cloud_atmosphere import profiles
from research.cloud_joint import prepare_joint
from research.cloud_ident_score import exposure
from research.r3_data import history_profiles
from research.decay_experiment import frozen_parameters,forecast,FOLDS,H
from research.decay_audit import BASE,event,PARENTS


class History:
    def __init__(self,rows):
        t=np.array([r['times'][-1]/86400 for r in rows])
        self.days=np.unique(np.floor(t).astype(int)[:,None]-np.arange(27))
        log,drv=profiles(self.days)
        self.log=torch.from_numpy(log)
        self.drv=torch.from_numpy(drv)
        self.cos=torch.cos((torch.arange(12,dtype=torch.double)+.5)*np.pi/12)

    def index(self,rows):
        t=np.array([r['times'][-1]/86400 for r in rows])
        j=np.searchsorted(self.days,np.floor(t))
        if np.any(j>=len(self.days)) or np.any(j<26) or not np.array_equal(
                self.days[j[:,None]-np.arange(27)],np.floor(t)[:,None]-np.arange(27)):
            raise ValueError('Incomplete history')
        return torch.from_numpy(j),torch.from_numpy(t%1)


@torch.no_grad()
def assess(records,fold):
    """Predict from development prefixes and trailing drivers only. Times in Unix seconds."""
    if fold not in FOLDS or not records:raise ValueError('Expected a development fold')
    rows=[{k:r[k] for k in ('times','history','issue','id','cloud')} for r in records]
    if any(r['cloud'] not in PARENTS or event(r['cloud'])!=fold or
           not 0<=r['issue']-r['times'][-1]<=86400 for r in rows):
        raise ValueError('Wrong development family or invalid issue')
    for r in rows:
        for pair,t in zip(r['history'],r['times'],strict=True):
            sat=Satrec.twoline2rv(*pair,WGS72)
            epoch=(sat.jdsatepoch-2440587.5+sat.jdsatepochF)*86400
            if not abs(t-epoch)<1e-4 or sat.satnum!=int(r['id']):
                raise ValueError('Element epoch or catalogue ID mismatch')
    env=History(rows)
    s,(j,f),x=prepare_joint(rows,env)
    area=exposure(s,(j,f),x,env,None)
    tokens,mask,ctx,raw,prior,recent=x
    ctx=ctx.clone()
    ctx[:,4]+=(area/raw).log()/3
    days,loc=torch.unique(j,return_inverse=True)
    k=days[:,None]+torch.arange(-26,1)
    projected=history_profiles(env.log[k]).flatten(0,1).numpy()
    params=frozen_parameters((tokens,mask,ctx,area,prior*area/raw,recent),
                            env.drv[k].mean(1)[loc],fold)
    if not all(np.isfinite(v).all() for v in (*params,projected)):
        raise ValueError('Nonfinite inputs')
    delta=np.array([(r['issue']-r['times'][-1])/86400 for r in rows])
    result=[]
    for h in H:
        table=pd.DataFrame({'id':[r['id'] for r in rows],'h':h,'effective_area':params[0],
                            'tau':params[1]})
        steps=2*(2*(h+1)+int(fold=='cosmos1408' and h>30))
        for mode,name in enumerate(('absolute','relative')):
            z=forecast(s.numpy(),h+delta,steps,loc.numpy()*185,f.numpy(),projected,
                       env.cos.numpy(),*params,mode)
            table[name]=np.isfinite(z[:,0])
            table[name+'_days_from_issue']=np.where(table[name],z[:,0]-delta,np.nan)
        table['sensitive']=table.absolute!=table.relative
        result.append(table)
    return pd.concat(result,ignore_index=True)


def replay(out):
    out.mkdir(parents=True,exist_ok=False)
    tables=[]
    for fold in FOLDS:
        for panel in ('original','sync'):
            rows=[r for r in json.loads((BASE/(panel+'.json')).read_text()) if event(r['cloud'])==fold]
            for r in rows:r.pop('targets',None)
            tables.append(assess(rows,fold).assign(panel=panel,fold=fold))
    watch=pd.concat(tables,ignore_index=True)
    keys=['panel','id','h']
    ref=pd.concat([pd.read_csv(f'results/decay-physics-v1/{fold}_{h}.csv',dtype={'id':str})
                   for fold in FOLDS for h in H])
    p=watch.merge(ref,on=keys,validate='1:1',suffixes=('','_ref'))
    assert len(p)==len(watch)==len(ref)
    for name,old in [('effective_area','area'),('tau','tau_ref')]:
        np.testing.assert_allclose(p[name],p[old],rtol=1e-8)
    assert (p.absolute==p.baseline_fine).all() and (p.relative==p.fine).all()
    watch.to_csv(out/'watch.csv',index=False,mode='x')
    print(len(watch),'verified prefix forecasts')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    replay(cli.parse_args().out)
