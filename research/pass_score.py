"""Paired catalogue proxy evaluation. A match requires the same unordered pair."""
import json,argparse
from pathlib import Path
import numpy as np
import pandas as pd
from orbital_lab.conjunction import interpolate
from research.pass_inputs import H


def lookup(rows,radius):
    return {(a['i'],a['j']):a for a in rows if a['km']<=radius}


def metrics(ref,alerts,good):
    hit=ref.keys() & alerts.keys()
    missed=ref.keys()-hit
    seconds=[abs(ref[k]['t']-alerts[k]['t']) for k in hit]
    return dict(ref=len(ref),alerts=len(alerts),hits=len(hit),miss=len(missed),
                extra=len(alerts)-len(hit),within60=sum(t<=60 for t in seconds),
                missed_invalid=sum(not(good[i] and good[j]) for i,j in missed),
                edge=sum(a['edge'] for a in ref.values()),interior_hits=sum(not ref[k]['edge'] for k in hit),
                valid=int(sum(good)),objects=len(good))


def at(y,i,j,t,step):
    k=min(int(t//step),len(y)-2)
    return interpolate(y[k,i]-y[k,j],y[k+1,i]-y[k+1,j],step,t/step-k)


def compare(path,fine,stats,detail,numerics):
    family,h=path.stem.split('_')
    h=int(h)
    hits=json.loads(path.read_text())
    with np.load(path.with_suffix('.npz')) as data:
        y={m:data[m] for m in hits}
        t=data['t']
        ids=data['ids']
    step=t[1]-t[0]
    valid={m:np.isfinite(a).all((0,2)) for m,a in y.items()}
    assert valid['target'].all()
    if h==1:
        for m in ['sgp4','shared','regression']:
            hits['fresh_'+m]=hits[m]
            valid['fresh_'+m]=valid[m]
            y['fresh_'+m]=y[m]
    meta=dict(family=family,h=h)
    if (fine/path.name).exists():
        high=json.loads((fine/path.name).read_text())
        for m,rows in high.items():
            for radius in [5,10,25,50]:
                a=lookup(hits[m],radius)
                b=lookup(rows,radius)
                common=a.keys()&b.keys()
                numerics.append(dict(**meta,model=m,radius=radius,n=len(b),changed=len(a.keys()^b.keys()),
                    max_km=max([abs(b[k]['km']-a[k]['km']) for k in common],default=0),
                    max_s=max([abs(b[k]['t']-a[k]['t']) for k in common],default=0)))
    for radius in [5,25]:
        ref=lookup(hits['target'],radius)
        for m,rows in hits.items():
            if m=='target':
                continue
            good=valid[m]
            # Later reference coverage is conditional on a second usable TLE for both.
            base={k:a for k,a in ref.items() if m!='later' or good[k[0]] and good[k[1]]}
            for factor in (1,2):
                alerts=lookup(rows,radius*factor)
                stats.append(dict(**meta,model=m,radius=radius,factor=factor,**metrics(base,alerts,good)))
            if radius!=25:
                continue
            candidates=lookup(rows,50)
            for (i,j),a in base.items():
                b=candidates.get((i,j))
                q=dict(**meta,model=m,i=ids[i],j=ids[j],km=a['km'],speed=a['speed'],edge=a['edge'],
                       t=a['t'],pred_km=b['km'] if b else np.nan,pred_t=b['t'] if b else np.nan,
                       invalid=not (good[i] and good[j]))
                if not q['invalid']:
                    actual=at(y['target'],i,j,a['t'],step)
                    delta=at(y[m],i,j,a['t'],step)[:3]-actual[:3]
                    normal=actual[3:]/np.linalg.norm(actual[3:])
                    q.update(relative=np.linalg.norm(delta),plane=np.linalg.norm(delta-normal*(delta@normal)),
                             parallel=abs(delta@normal))
                detail.append(q)
        for tag in ('','fresh_'):
            for factor in (1,2):
                first,second=tag+'sgp4',tag+'shared'
                alerts=lookup(hits[second],radius*factor)
                alerts.update(lookup(hits[first],radius*factor))
                stats.append(dict(**meta,model=tag+'union',radius=radius,factor=factor,
                             **metrics(ref,alerts,valid[first]|valid[second])))


def run(root,fine,out):
    out.mkdir(exist_ok=False)
    stats,detail,numerics=[],[],[]
    for h in H:
        for name in ('fengyun','both2009','cosmos1408'):
            compare(root/f'{name}_{h}.json',fine,stats,detail,numerics)
    df=pd.DataFrame(stats)
    df.to_csv(out/'cells.csv',index=False)
    pd.DataFrame(detail).to_csv(out/'errors.csv',index=False)
    pd.DataFrame(numerics).to_csv(out/'convergence.csv',index=False)
    a=df.groupby(['h','radius','model','factor']).sum(numeric_only=True).reset_index()
    a['recall']=a.hits/a.ref
    a['precision']=a.hits/a.alerts
    a.to_csv(out/'summary.csv',index=False)
    print(a.query("radius==25 and factor==1 and model in ['sgp4','shared','fresh_shared','latest']")[
        ['h','model','ref','alerts','hits','within60','missed_invalid','recall','precision']].round(3).to_string(index=False))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for k in ('root','fine','out'):
        cli.add_argument('--'+k,required=True,type=Path)
    run(**vars(cli.parse_args()))
