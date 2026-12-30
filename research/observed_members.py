"""All known historical development IDs. Membership forecast uses only prefixes."""
import json
import numpy as np
import pandas as pd
from research.observed_inputs import ROOT,DAY,histories,prefixes,event,FAMILIES,H,sgp,probes,save
from research.exposure_score import read,counts,summary,RADII,take
from research.cloud_exposure import mixed_exposure
from research.exposure_replay import valid

OUT=ROOT.parent/'observed-members-v1'

def classify(times,cut):
    if not times or times[0]>cut:return 'late'
    return 'recent' if times[np.searchsorted(times,cut,side='right')-1]>=cut-14*DAY else 'stale'

def run(out=OUT):
    out.mkdir(exist_ok=False)
    sample=json.loads((ROOT/'sample.json').read_text())
    bounds=[dict(id=k,cloud=r['cloud'],issue=r['start']+120*DAY) for k,r in sample.items()]
    tracks,_=histories({'members':bounds},True)
    issued={r['id'] for r in prefixes()}
    rows=[]; metrics=[]
    for g in FAMILIES:
        group=[r for r in bounds if event(r['cloud'])==g]
        cut=group[0]['issue']
        assert all(r['issue']==cut for r in group)
        status={}; pairs={}
        for r in group:
            k=r['id']
            ts,data=tracks.get(k,([],{}))
            prefix=[t for t in ts if t<=cut]
            if prefix:
                pairs[k]=data[prefix[-1]]
                status[k]='issued' if k in issued else 'extra'
            else:
                assert k not in issued
                status[k]=classify([sample[k]['pairs']['first'][0]],cut)
                assert status[k] in ('late','stale')
        for h in H:
            folder=out/f'{g}_{h}'
            folder.mkdir()
            center=cut+h*DAY
            y=sgp(list(pairs.values()),np.array([center]))
            ok=valid(y)
            ids=np.array(list(pairs))[ok]
            x=mixed_exposure(y[0,ok])
            refs={k:v['pairs'][str(120+h)][1] for k,v in sample.items() if k in status and str(120+h) in v['pairs']}
            t=np.arange(-3240.,3240.1,15.)
            save(folder,'all',np.array(list(refs)),t,sgp(list(refs.values()),center+t),probes(),512)
            b=read(folder,'all')
            truth=counts(b['fixed'])
            old=read(ROOT/f'{g}_{h}','wide')
            assert issued.intersection(b['ids'])==set(old['ids'])
            np.testing.assert_allclose(old['fixed'],b['fixed'][:,take(b,old['ids'])],atol=1e-9)
            groups=np.array([status[k] for k in ids])
            np.savez_compressed(folder/'forecast.npz',ids=ids,status=groups,mixed=x,excluded=np.array(list(pairs))[~ok])
            for method,est in [('issued',counts(x[:,groups=='issued'])),('recent',counts(x))]:
                for j,r in enumerate(RADII):
                    metrics.append(dict(family=g,h=h,radius=r,method=method,**summary(est[:,j],truth[:,j])))
            for kind in ('issued','extra','late','stale'):
                keys=[k for k in b['ids'] if status[k]==kind]
                rows.append(dict(family=g,h=h,kind=kind,indexed=list(status.values()).count(kind),
                    predicted=sum(groups==kind),reference=len(keys),overlap=len(set(ids)&set(keys)),
                    occupancy=b['fixed'][:,take(b,keys),1].sum()/len(truth)))
    pd.DataFrame(rows).to_csv(out/'coverage.csv',index=False)
    pd.DataFrame(metrics).to_csv(out/'scores.csv',index=False)
    print(pd.DataFrame(rows).groupby('kind').sum(numeric_only=True))
    print(pd.DataFrame(metrics).query('radius==150').groupby(['family','method']).mae.mean())
if __name__=='__main__':run()
