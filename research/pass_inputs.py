"""Construct development-only cutoffs for matched forecasts and later GP checks."""
import json
from pathlib import Path
from bisect import bisect_right
from research.periodic_replay import BASE, DAY, histories, select

H=(1,3,7,14,30,90,180)
ROOT=Path('results/pass-input-v1')


def build(root=ROOT,lead=1):
    rows=json.loads((BASE/'sync.json').read_text())
    root.mkdir(exist_ok=False)
    bounds=[dict(r,issue=r['issue']+7*DAY) for r in rows]
    tracks,audit=histories({'sync':rows,'extended':bounds},True)
    (root/'audit.json').write_text(json.dumps(audit))
    for h in H:
        batch=[]
        for r in rows:
            if str(h) not in r['targets']:
                continue
            prefix={k:r[k] for k in ['issue','id','cloud','times','history']}
            center=r['issue']+h*DAY
            target,pair=r['targets'][str(h)]
            times,data=tracks.get(r['id'],([],{}))
            # Use a single scheduled update exactly at the desired cutoff.
            anchor=dict(prefix,issue=center-(lead+1)*DAY)
            update,latest,_=select(anchor,(times,data),2,1,0)
            if update is anchor or (h==1 and lead==1):
                update=prefix
            if h==1 and lead==1:
                latest=(r['times'][-1],r['history'][-1])
            assert max(update['times'][-1],latest[0])<=center-lead*DAY<target
            assert abs(target-center)<=DAY/4
            j=bisect_right(times,center+DAY/4)
            later=data[times[j]] if j<len(times) and times[j]<=center+DAY else None
            batch.append(dict(prefix=prefix,update=update,latest=latest[1],center=center,
                              target=pair,later=later,confirmed=data.get(target)==tuple(pair)))
        print(h,len(batch),sum(r['confirmed'] for r in batch),sum(bool(r['later']) for r in batch),flush=True)
        (root/f'{h}.json').write_text(json.dumps(batch))

if __name__=='__main__':
    import sys
    if '--half' in sys.argv:
        build(Path('results/pass-input-12h-v1'),.5)
    else:
        build()
