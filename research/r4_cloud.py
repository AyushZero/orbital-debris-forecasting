"""Fixed projections for 3D spatial W1 and censored population accounting."""
import json
import numpy as np
import pandas as pd
from research.cloud_cal_audit import load,shape
from research.cloud_panel import OUT as BASE
from research.r3_train import ROOT,FOLDS,H,cache,R,MODES
from research.r4_recovery import OUT

def directions():
    u=np.random.default_rng(404).normal(size=(256,3))
    return u/np.linalg.norm(u,axis=1)[:,None]

def sliced(p,q,u):
    assert p.shape==q.shape and len(p)
    return np.abs(np.sort(p@u.T,axis=0)-np.sort(q@u.T,axis=0)).mean(0)

def write(name,rows):
    pd.DataFrame(rows).to_csv(OUT/(name+'.csv'),index=False,mode='x')

def main():
    c=cache()
    geo=[]; survival=[]; support=[]
    u=directions()
    for sync,panel in enumerate(('original','sync')):
        rows=json.loads((BASE/(panel+'.json')).read_text())
        ids=np.flatnonzero(c.sync==sync)
        assert [r['id'] for r in rows]==list(c.ids[ids])
        cloud=np.array([r['cloud'] for r in rows])
        hp=(R*(c.s[ids,6]*(1-c.s[ids,2])-1)).numpy()
        levels=np.digitize(hp,[400,450,600])
        recent=c.dynamic.log[c.loc[ids]*185,14]
        trend=c.dynamic.log[c.loc[ids]*185+180,14]-c.old.log[c.loc[ids],14]
        for name in np.unique(cloud):
            sel=cloud==name
            support.append(dict(panel=panel,cloud=name,n=sel.sum(),perigee=np.median(hp[sel]),
                recent450=np.median(recent[sel].exp().numpy()),trend_multiplier=np.median(trend[sel].exp().numpy())))
        for j,h in enumerate(H):
            matched=np.array([str(h) in r['targets'] for r in rows])
            status=c.status[ids,j].copy()
            # LATER: catalogue date at least two days beyond OR a later tracked epoch.
            # Earlier decay and contradictory later tracking are flagged, never assumed alive.
            later=np.array([any(v[0]>r['issue']+(h+1)*86400 for v in r['targets'].values()) for r in rows])
            conflict=(status==1)&later
            status[(status<0)&later]=0
            status[conflict]=-1
            new={}
            for mode in MODES:
                values=np.empty((len(c.ids),7))
                live=np.empty(len(c.ids),bool)
                for fold in FOLDS:
                    with np.load(ROOT/f'{fold}_{mode}_{h}.npz') as a:
                        ix=a['ix']
                        assert np.array_equal(ix,np.flatnonzero(c.family==fold))
                        values[ix]=a['states']
                        live[ix]=a['live']
                new[mode]=values[ids[matched]]
                if mode in ('unit','direct'):continue
                for name in np.unique(cloud):
                    for level in [-1,0,1,2,3]:
                        sel=(cloud==name)&((levels==level)|(level==-1))
                        if not sel.any():continue
                        died=~live[ids][sel]
                        early=status[sel]==1
                        alive=status[sel]==0
                        survival.append(dict(panel=panel,h=h,cloud=name,band=level,model=mode,n=sel.sum(),
                            matched=matched[sel].sum(),conflict=conflict[sel].sum(),earlier=early.sum(),later=alive.sum(),
                            censored=(~(early|alive)).sum(),crossed=died.sum(),hits=(early&died).sum(),
                            false_exit=(alive&died).sum(),unmatched_exits=(~matched[sel]&died).sum()))
            if not sync:continue
            keys,q,old,_,_=load(panel,h)
            assert np.array_equal(keys,c.ids[ids[matched]])
            new.update({name:old[name] for name in ('sgp4','calibrated','fixed')})
            ok=np.logical_and.reduce([a[:,6].astype(bool) for a in new.values()])
            for name in np.unique(cloud):
                for mode,a in new.items():
                    for mask,keep in [('common',ok),('pair',(a[:,6]*new['sgp4'][:,6]).astype(bool))]:
                        t=keep&(cloud[matched]==name)
                        data=sliced(a[t,:3],q[t,:3],u)
                        ref=sliced(new['sgp4'][t,:3],q[t,:3],u)
                        geo.append(dict(h=h,cloud=name,model=mode,mask=mask,n=t.sum(),
                              sw1=data.mean(),sgp4=ref.mean(),first128=data[:128].mean(),last128=data[128:].mean(),
                              **shape(a[t],q[t])))
    write('geometry',geo)
    write('survival',survival)
    write('support',support)
if __name__=='__main__':main()
