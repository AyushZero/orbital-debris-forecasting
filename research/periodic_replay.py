"""Development GP replay. Reissues are independent forecasts, not a new fixed-horizon fit."""
import argparse
from bisect import bisect_right,bisect_left
from collections import Counter,defaultdict
import csv
from datetime import datetime
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
from sgp4.api import Satrec,WGS72
import torch
from research.decay_audit import BASE,parameters,inputs,event,evolve,H
from research.decay_geometry import split

DAY=86400
LAUNCH={'fengyun':'99025','cosmos1408':'82092','iridium':'97051','cosmos2251':'93036'}
POLICIES={'fixed':(0,0),'weekly':(7,0),'weekly_lag':(7,1),'monthly':(30,0)}


def histories(groups,drop_conflicts=False):
    spans={}
    for rows in groups.values():
        for r in rows:
            key=r['id']
            a,b,cloud=spans.get(key,(np.inf,-np.inf,r['cloud']))
            assert cloud==r['cloud'] and cloud in LAUNCH
            spans[key]=(min(a,r['issue']-14*DAY),max(b,r['issue']+175*DAY),cloud)
    tracks=defaultdict(dict)
    conflicts=set()
    audit=Counter()
    for year in (2007,2008,2009,2010,2021,2022):
        with open(f'data/raw/gp-annual-{year}.csv',encoding='utf-8-sig') as stream:
            reader=csv.reader(stream)
            assert next(reader)==['NORAD_CAT_ID','OBJECT_TYPE','EPOCH','DECAY_DATE','TLE_LINE1','TLE_LINE2']
            for key,kind,epoch,_,l1,l2 in reader:
                if key not in spans or kind!='DEBRIS':continue
                start,end,cloud=spans[key]
                t=datetime.fromisoformat(epoch).timestamp()
                if not start<=t<=end:continue
                if l1[2:7]!=key or l2[2:7]!=key or l1[9:14]!=LAUNCH[cloud]:
                    audit['identity_rejected']+=1
                    continue
                if float(l2[52:63])<=6.5:
                    audit['deep_rejected']+=1
                    continue
                if t in tracks[key]:
                    audit['duplicate']+=1
                    if tracks[key][t]!=(l1,l2):
                        audit['different_pair']+=1
                        a,b=tracks[key][t]
                        if (float(a[53:59]),int(a[59:61]),b[8:63])!=(float(l1[53:59]),int(l1[59:61]),l2[8:63]):
                            audit['different_dynamics']+=1
                            conflicts.add((key,t))
                    continue
                tracks[key][t]=(l1,l2)
                audit['accepted']+=1
    audit['conflict_epochs']=len(conflicts)
    if drop_conflicts:
        for k,t in conflicts:del tracks[k][t]
        audit['dropped']=len(conflicts)
    print(audit,flush=True)
    return {k:(sorted(v),v) for k,v in tracks.items()},audit


def schedule(issue,h,cadence,lag):
    if not cadence:return []
    return [issue+(d-lag)*DAY for d in range(cadence,h,cadence)]


def select(row,track,h,cadence,lag):
    """Only epochs available by a scheduled cutoff enter a prefix. No target argument."""
    times,data=track
    first=row['times'][-1]
    last=first
    prefix=row
    latest=(first,row['history'][-1])
    updates=0
    for cutoff in schedule(row['issue'],h,cadence,lag):
        end=bisect_right(times,cutoff)
        if not end or times[end-1]<=last:continue
        t=times[end-1]
        latest=(t,data[t])
        start=bisect_left(times,t-14*DAY,0,end)
        if t-times[start]<7*DAY:continue
        ts=times[start:end]
        prefix=dict(id=row['id'],cloud=row['cloud'],times=ts,history=[data[u] for u in ts])
        updates+=1
        last=t
    return prefix,latest,updates


def gp(anchor,target):
    epoch,pair=anchor
    if epoch>=target:raise ValueError('Forecast origin must precede reference')
    sat=Satrec.twoline2rv(*pair,WGS72)
    if abs((sat.jdsatepoch-2440587.5+sat.jdsatepochF)*DAY-epoch)>.001:
        raise ValueError('TLE epoch mismatch')
    # Match the archived split Julian date, without rounding the TLE epoch to CSV precision.
    day,seconds=divmod(target,DAY)
    code,p,v=sat.sgp4(2440587.5+day,seconds/DAY)
    return p,code


@torch.no_grad()
def score(rows,tracks,b,panel,h,policy):
    cadence,lag=POLICIES[policy]
    records=[]
    meta=[]
    gp_pos=[]
    latest_pos=[]
    for r,t in zip(rows,b['times'],strict=True):
        prefix,newest,n=select(r,tracks.get(r['id'],([],{})),h,cadence,lag)
        origin=prefix['times'][-1]
        anchor=(origin,prefix['history'][-1])
        p,code=gp(anchor,t)
        l,code2=gp(newest,t)
        records.append(prefix)
        gp_pos.append(p)
        latest_pos.append(l)
        meta.append(dict(panel=panel,h=h,policy=policy,id=r['id'],cloud=r['cloud'],
            issue=r['issue'],origin=origin,target=t,lead=(t-origin)/DAY,updates=n,
            latest_lead=(t-newest[0])/DAY,gp_code=code,latest_code=code2))
    df=pd.DataFrame(meta)
    s=inputs(records)[0]
    ctx=SimpleNamespace(s=s,ids=df.id.to_numpy(),family=df.cloud.map(event).to_numpy())
    ref=b['reference']
    def add(m,p,valid):
        ok=np.asarray(valid)&np.isfinite(p).all(axis=1)
        df[m+'_invalid']=~ok
        df[m]=np.where(ok,np.linalg.norm(p-ref[:,:3],axis=1),20000.)
        angle=np.full(len(p),np.nan)
        angle[ok]=split(ref[ok],p[ok])[-1]
        df[m+'_angle']=angle
    add('sgp4',np.array(gp_pos),df.gp_code==0)
    add('latest',np.array(latest_pos),df.latest_code==0)
    for m,z in parameters(records,ctx).items():
        p,v,valid=evolve(s,s.new_tensor(df.lead.to_numpy()),z)
        add(m,p.numpy(),valid.numpy())
    return df


def run(out,drop_conflicts=False):
    torch.set_num_threads(1)
    out.mkdir(parents=True,exist_ok=False)
    groups={p:json.loads((BASE/(p+'.json')).read_text()) for p in ('original','sync')}
    old=pd.read_csv('results/decay-audit-v3/objects.csv',dtype={'id':str})
    tracks,audit=histories(groups,drop_conflicts)
    (out/'ingest.json').write_text(json.dumps(audit,indent=2))
    for panel,rows in groups.items():
        for h in H:
            ids=[r for r in rows if str(h) in r['targets']]
            ref=old[(old.panel==panel)&(old.h==h)&old.matched]
            prefixes=[{k:r[k] for k in ('issue','id','cloud','times','history')} for r in ids]
            with np.load(BASE/f'{panel}_{h}d.npz') as b:
                assert np.array_equal(b['ids'],[r['id'] for r in ids]) and np.array_equal(b['ids'],ref.id)
                clocks=[r['issue']+h*DAY if panel=='sync' else r['targets'][str(h)][0] for r in ids]
                np.testing.assert_allclose(b['times'],clocks,atol=.001,rtol=0)
                for r in ids:
                    # Also guard the epoch of the element mapped onto the common sync clock.
                    assert r['targets'][str(h)][0]>r['issue']+(h-2)*DAY
                tables=[]
                for policy in POLICIES:
                    q=score(prefixes,tracks,b,panel,h,policy)
                    if policy=='fixed':
                        for m in ['shared','regression','sgp4']:
                            np.testing.assert_allclose(q[m],ref[m+'_km'],atol=.001,rtol=0,err_msg=m)
                    tables.append(q)
                    print(panel,h,policy,len(q),round(q.lead.median(),2),flush=True)
                pd.concat(tables).to_csv(out/f'{panel}_{h}.csv',mode='x',index=False)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    cli.add_argument('--drop-conflicts',action='store_true')
    run(**vars(cli.parse_args()))
