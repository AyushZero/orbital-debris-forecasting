"""Development-only feature cache and training labels. No reserve access."""
import csv,hashlib,json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import torch
from research.cloud_joint_train import dataset,WINDOWS,event
from research.cloud_joint import prepare_joint
from research.cloud_phase import companions,FOLDS
from research.cloud_ident_probe import extended
from research.cloud_ident_score import exposure
from research.cloud_joint_env import Climate
from research.cloud_winding_train import attach
from research.cloud_density import AREA

ROOT=Path('results/r3-v1')
H=(30,90,180)
MODES=('legacy','exposure','decay','unit','direct','peer')

def history_profiles(log):
    """Last 7 days relax toward trailing 27 days, bounded log trend over 27 days."""
    base=log.exp().mean(1).log()
    short=log[:,-7:].exp().mean(1).log()
    prior=log[:,:7].exp().mean(1).log()
    t=torch.arange(185,dtype=log.dtype)[None,:,None]
    return base[:,None]+(short-base)[:,None]*(-t/7).exp()+.5*(short-prior).clamp(-.6,.6)[:,None]*(1-(-t/27).exp())

def censor(days):
    return np.where(days < -1,1,np.where(days>1,0,-1))

def build():
    torch.set_num_threads(1)
    rows,blocks,s,ix,x,_=dataset()
    assert set(r['cloud'] for r in rows)=={'fengyun','cosmos1408','cosmos2251','iridium'}
    ids=np.array([r['id'] for r in rows])
    family=np.array([event(r['cloud']) for r in rows])
    val=np.array([int(hashlib.sha256(('r2-'+i).encode()).hexdigest(),16)%5==0 for i in ids])
    env=extended()
    j,f=env.index(rows)
    day,loc=torch.unique(j,return_inverse=True)
    calendar=day[:,None]+torch.arange(-26,1)
    # extended() covers 15 preceding days. Complete earlier days for causal forcing.
    if not np.array_equal(env.days[calendar],env.days[day][:,None]+np.arange(-26,1)):
        from research.cloud_atmosphere import profiles
        needed=env.days[day][:,None]+np.arange(-26,1)
        missing=np.setdiff1d(needed,env.days)
        extra,_=profiles(missing)
        days=np.r_[env.days,missing]
        order=days.argsort()
        idx=order[np.searchsorted(days[order],needed)]
        assert np.array_equal(days[idx],needed)
        log=torch.cat((env.log,torch.from_numpy(extra)))[idx]
    else: log=env.log[calendar]
    climate=Climate(env)
    assert torch.allclose(log.exp().mean(1).log(),climate.log[day])
    dynamic=SimpleNamespace(log=history_profiles(log).flatten(0,1),cos=env.cos,
        drv=climate.drv[day].repeat_interleave(185,0))
    old=SimpleNamespace(log=climate.log[day],drv=climate.drv[day],cos=env.cos)
    tokens,mask,ctx,raw,prior,recent=x
    area=exposure(s,(j,f),x,env,None)
    ctx2=ctx.clone()
    ctx2[:,4]+= (area/raw).log()/3
    new=(tokens,mask,ctx2,area,prior*area/raw,recent)
    # Exact panel boundary from source length, including origins at the common epoch.
    from research.cloud_panel import OUT
    sync=np.arange(len(rows))>=len(json.loads((OUT/'original.json').read_text()))
    peer=np.zeros((len(rows),3))
    def context(parts):
        out=peer.copy()
        for sel in parts:
            k=np.flatnonzero(sel)
            out[k]=companions([rows[i] for i in k],s[k],tuple(v[k] for v in new))[0].numpy()
        return torch.from_numpy(out)
    train_peer=context([(sync==p)&(val==v) for p in (False,True) for v in (False,True)])
    test_peer=context([~sync,sync])
    with open('data/raw/space-track/satcat.csv',encoding='utf-8-sig') as stream:
        keep=set(ids)
        dates={r['NORAD_CAT_ID']:r['DECAY'] for r in csv.DictReader(stream) if r['NORAD_CAT_ID'] in keep}
    issue=np.array([r['issue'] for r in rows])/86400
    delta=issue-np.array([r['times'][-1] for r in rows])/86400
    decay=np.array([dates[i] or 'NaT' for i in ids],dtype='datetime64[D]')
    days=(decay-issue.astype('datetime64[D]')).astype('timedelta64[D]').astype(float)
    days[np.isnat(decay)]=np.nan
    status=censor(days[:,None]-np.array(H))
    train={}
    for fold in FOLDS:
        b=attach(rows,blocks,fold)
        train[fold]=[(k,d,y,aux,list(WINDOWS)[(i//2)%len(WINDOWS)]) for i,(k,d,y,aux) in enumerate(b)]
    path=ROOT/'cache.pt'
    assert not path.exists()
    torch.save(dict(ids=ids,s=s,loc=loc,f=f,x=x,new=new,old=old,dynamic=dynamic,train=train,
        val=val,family=family,sync=sync,status=status,delta=delta,train_peer=train_peer,test_peer=test_peer),path)
    print(len(ids),len(day),status.shape,torch.isfinite(dynamic.log).all())
if __name__=='__main__':build()
