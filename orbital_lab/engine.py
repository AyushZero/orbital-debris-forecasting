"""Development-only tracked forecasts in TEME km, km/s. Absolute clocks in UTC."""
import json
from functools import lru_cache
from pathlib import Path
import numpy as np
import torch
from sgp4.api import Satrec,WGS72
from research.cloud_memory import inputs,Memory,event,evolve
from research.cloud_memory_train import BASE,OUT
from research.r6_models import prefix
from research.attribution import regression,OUT as LINEAR

PARENTS=['cosmos1408','fengyun','iridium','cosmos2251']
MODELS=['shared','regression','least_squares','sgp4']
R=6378.135
DAY=86400.
PORTABLE=not (BASE/'sync.json').exists()
EXPORT=Path('examples/research_r')
EVIDENCE=json.loads(Path(__file__).with_name('evidence.json').read_text(encoding='utf8'))

@lru_cache(None)
def demo_inputs():
    return json.loads(Path(__file__).with_name('portable.json').read_text())

def demo_records():
    """Artificial TLE ensemble for exercising the four propagators offline."""
    from sgp4.io import fix_checksum
    template=json.loads(Path('examples/orbit.json').read_text())['tle']
    sats=[Satrec.twoline2rv(*pair) for pair in template]
    times=[(s.jdsatepoch-2440587.5+s.jdsatepochF)*DAY for s in sats]
    for index,parent in enumerate(PARENTS):
        rng=np.random.default_rng(340+index)
        for i in range(128):
            phase,node,dn=rng.normal(size=3)*[7,.15,.01]
            history=[]
            for (a,b),t in zip(template,times):
                angle=(float(b[43:51])+phase+360*dn*(t-times[-1])/DAY)%360
                raan=(float(b[17:25])+node)%360
                motion=float(b[52:63])+dn
                b=f'{b[:17]}{raan:8.4f}{b[25:43]}{angle:8.4f} {motion:11.8f}{b[63:]}'
                history.append((a,fix_checksum(b)))
            yield dict(id=f'DEMO-{index}-{i:03}',cloud=parent,issue=times[-1],
                       history=history,times=times)

@lru_cache(None)
def records(panel='sync'):
    if panel not in ('sync','original'):raise ValueError('development panel required')
    if PORTABLE:
        if panel!='sync':raise ValueError('original panel requires local archives')
        return list(demo_records())
    rows=json.loads((BASE/(panel+'.json')).read_text())
    assert set(r['cloud'] for r in rows)==set(PARENTS)
    return rows

@lru_cache(None)
def weights(fold,linear):
    if fold not in {event(p) for p in PARENTS}:raise ValueError('invalid fold')
    if PORTABLE:
        name='regression' if linear else 'shared'
        meta=json.loads((EXPORT/f'{name}_{fold}.json').read_text())
        meta.update(ids=[],nets={'shared':meta['weights']})
    else:
        meta=json.loads(((LINEAR if linear else OUT)/(fold+'.json')).read_text())
    models=[]
    for state in (meta['weights'] if linear else meta['nets']['shared']):
        m=regression() if linear else Memory('shared')
        m.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in state.items()})
        models.append(m.eval())
    assert len(models)==5
    return set(meta['ids']),torch.tensor(meta['mu'],dtype=torch.double),torch.tensor(meta['sd'],dtype=torch.double),models

class Tracked:
    @torch.no_grad()
    def __init__(self,rows):
        self.ids=[r['id'] for r in rows]
        self.fold=event(rows[0]['cloud'])
        if not all(event(r['cloud'])==self.fold for r in rows):raise ValueError('mixed training folds')
        self.origin=np.array([r['times'][-1] for r in rows])
        self.s,x,a=inputs(rows)
        self.params={}
        for name in MODELS[:2]:
            ids,mu,sd,models=weights(self.fold,name=='regression')
            if not ids.isdisjoint(self.ids):raise ValueError('training overlap')
            norm=((x-mu)/sd).clamp(-4,4)
            self.params[name]=torch.stack([m(norm,a) for m in models]).mean(0)
        fits=[]
        self.sats=[]
        for r in rows:
            sats=[Satrec.twoline2rv(*pair,WGS72) for pair in r['history']]
            times=[round(t*1e6) for t in r['times']]
            fits.append(prefix(sats,times)[5])
            self.sats.append(sats[-1])
        self.params['least_squares']=torch.cat(fits)
        recent,median,trend=a.T
        self.params['constant']=torch.stack((recent,recent,torch.ones_like(recent)),1)
        self.params['untrained']=torch.stack((recent,(median+trend)/2,
                                             torch.full_like(recent,2*np.sqrt(60))),1)

    @torch.no_grad()
    def at(self,name,utc):
        """Times are a shared 1D UTC grid or an explicit (samples,objects) grid."""
        utc=np.asarray(utc,float)
        n=len(self.ids)
        if utc.ndim==1:utc=np.broadcast_to(utc[:,None],(len(utc),n))
        if utc.ndim!=2 or utc.shape[1]!=n or not np.isfinite(utc).all() or (utc<self.origin).any():
            raise ValueError('invalid forecast clock')
        if name=='sgp4':
            columns=[]
            for i,sat in enumerate(self.sats):
                day,sec=np.divmod(utc[:,i],DAY)
                err,p,v=sat.sgp4_array(day+2440587.5,sec/DAY)
                state=np.column_stack([p,v])
                state[err!=0]=np.nan
                columns.append(state)
            return np.stack(columns,axis=1)
        dt=(utc-self.origin)/DAY
        k=np.tile(np.arange(n),len(dt))
        p,v,ok=evolve(self.s[k],self.s.new_tensor(dt.flatten()),self.params[name][k])
        out=np.column_stack([p,v]).reshape(len(dt),n,6)
        out[~ok.numpy().reshape(dt.shape)]=np.nan
        return out

def tracked(parent,n,seed):
    cohort=[r for r in records() if r['cloud']==parent]
    ix=np.sort(np.random.default_rng(seed).choice(len(cohort),min(n,len(cohort)),replace=False))
    rows=[cohort[i] for i in ix]
    issue=rows[0]['issue']
    if not all(r['issue']==issue for r in rows):raise ValueError('not simultaneous')
    return Tracked(rows),issue,len(cohort)

def curve(states,times):
    data=[]
    for t,y in zip(times,states):
        v=y[np.isfinite(y).all(1)]
        if not len(v):data.append([float(t),0,None,None,None,None]);continue
        h=np.linalg.norm(v[:,:3],axis=1)-R
        rms=np.sqrt(np.sum(np.var(v[:,:3],axis=0)))
        data.append([float(t),len(v),*np.percentile(h,[10,50,90]).tolist(),float(rms)])
    return data
