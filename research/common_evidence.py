"""Retrospective disjoint-fragment test of shared calendar changes. No forecast inputs."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from research.periodic_replay import histories,BASE,DAY,event
from research.native_elements import initial,R
from research.drag_forcing import daily,extended
from research.common_weather import ROOT

TRACKS={'fengyun':('CHAMP','GRACE-A'),'both2009':('CHAMP','GRACE-A'),
        'cosmos1408':('Swarm-A','Swarm-B')}


def observations(env):
    tracks=pd.concat([pd.read_csv(ROOT/f'cloud-{q}-v1/daily.csv') for q in ['cal','alt']])
    tracks=tracks[tracks.day.isin(env.days)].copy()
    assert not tracks.duplicated(['day','source']).any()
    # Use the published daily residuals as transfer factors, not absolute observations at 450 km.
    tracks['msis450']=env.log.numpy()[np.searchsorted(env.days,tracks.day),14]
    tracks['proxy450']=tracks.msis450+tracks.log_ratio
    return tracks


def weekly(groups,env):
    tracks,audit=histories(groups,drop_conflicts=True)
    people={r['id']:event(r['cloud']) for rows in groups.values() for r in rows}
    records=[]
    for family in TRACKS:
        ids=[i for i in tracks if people[i]==family and tracks[i][0]]
        start=int(min(tracks[i][0][0] for i in ids)//DAY)
        stop=int(max(tracks[i][0][-1] for i in ids)//DAY)
        calendar=np.arange(start,stop+1,7)
        # Fixed common profile for geometry normalization throughout the family.
        use=(env.days>=start)&(env.days<=stop)
        ref=np.median(env.log.numpy()[use],axis=0,keepdims=True)
        arcs=[]
        pairs=[]
        for key in ids:
            ts,data=tracks[key]
            days=np.array(ts)/DAY
            j=np.searchsorted(days,calendar)
            left=np.maximum(j-1,0)
            right=np.minimum(j,len(ts)-1)
            k=np.where(abs(days[left]-calendar)<abs(days[right]-calendar),left,right)
            ok=abs(days[k]-calendar)<=1.
            half=hashlib.sha256(('atm-'+key).encode()).digest()[0]%2
            for idx in np.flatnonzero(ok[:-1]&ok[1:]):
                a,b=k[idx:idx+2]
                arcs.append((int(calendar[idx]),key,half,days[b]-days[a]))
                pairs.extend([data[ts[a]],data[ts[b]]])
        s=initial(pairs).numpy()
        a,b=s[::2],s[1::2]
        d=pd.DataFrame(arcs,columns=['day','id','half','dt'])
        normal=daily((a+b)/2,np.zeros(len(a),dtype=int),ref,env.cos.numpy(),1).ravel()
        d['proxy']=np.log(b[:,5]/a[:,5])/(3*d.dt*normal)
        d['hp']=R*(a[:,6]*(1-a[:,2])-1)
        d['family']=family
        records.append(d)
    return pd.concat(records,ignore_index=True)


def changes(arcs,tracks):
    prev=arcs.copy()
    prev['day']+=7
    x=arcs.merge(prev,on=['family','id','day','half'],suffixes=('','_prev'),validate='1:1')
    # Signed symmetric change keeps negative/noisy GP slopes in the diagnostic.
    x['change']=(x.proxy-x.proxy_prev)/(x.proxy.abs()+x.proxy_prev.abs()).clip(lower=1e-12)
    data=[]
    for (family,day),g in x.groupby(['family','day']):
        obs={}
        for i,source in enumerate(TRACKS[family]):
            t=tracks[tracks.source==source]
            first=t[(t.day>=day-7)&(t.day<day)]
            second=t[(t.day>=day)&(t.day<day+7)]
            if first.empty or second.empty:continue
            for col in ['msis450','log_ratio','proxy450']:
                obs[f'{col}_{i}']=second[col].mean()-first[col].mean()
        for band,q in [('all',g),('low',g[g.hp_prev<550]),('high',g[g.hp_prev>=550])]:
            a=q[q.half==0].change
            b=q[q.half==1].change
            if min(len(a),len(b))<12:continue
            data.append(dict(family=family,day=day,band=band,n=len(q),a=a.median(),b=b.median(),
                             center=q.change.median(),nonpositive=(q.proxy<=0).mean(),**obs))
    return pd.DataFrame(data)


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    env=extended()
    tracks=observations(env)
    groups={p:json.loads((BASE/(p+'.json')).read_text()) for p in ['original','sync']}
    arcs=weekly(groups,env)
    q=changes(arcs,tracks)
    q.to_csv(out/'weekly.csv',mode='x',index=False)
    summary=[]
    for (family,band),g in q.groupby(['family','band']):
        g=g.set_index('day')
        d=dict(family=family,band=band,weeks=len(g),median_pairs=g.n.median(),
               nonpositive=g.nonpositive.mean(),halves=g.a.corr(g.b,method='spearman'))
        for name in ['msis450_0','proxy450_0','proxy450_1','log_ratio_0','log_ratio_1']:
            lag=g[name].copy()
            lag.index+=28
            pair=pd.concat([g.center,g[name],lag.rename('lag')],axis=1).dropna()
            d[name+'_n']=len(pair)
            if len(pair)>=8:
                d[name]=pair.center.corr(pair[name],method='spearman')
                d[name+'_lag']=pair.center.corr(pair.lag,method='spearman')
        summary.append(d)
    a=pd.DataFrame(summary)
    a.to_csv(out/'evidence.csv',mode='x',index=False)
    print(a[['family','band','weeks','median_pairs','nonpositive','halves','proxy450_0_n',
             'proxy450_0','proxy450_0_lag','proxy450_1','msis450_0']].round(3).to_string(index=False))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    run(cli.parse_args().out)
