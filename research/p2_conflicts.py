"""Check exact frozen rows against all competing development GP records."""
import json,csv
from datetime import datetime
from collections import defaultdict,Counter
from pathlib import Path

def run():
    root=Path('results/p2-reference-v1')
    issues=json.loads((root/'audit.json').read_text())['mismatches']
    rows=json.loads(Path('results/cloud-bridge-v1/sync.json').read_text())
    wanted={(r['id'],t):tuple(p) for r in rows if r['id'] in issues for t,p in zip(r['times'],r['history']) if t in issues[r['id']]}
    pairs=defaultdict(set)
    for year in (2007,2009,2022):
        with open(f'data/raw/gp-annual-{year}.csv',encoding='utf-8-sig') as stream:
            for k,kind,epoch,_,a,b in csv.reader(stream):
                if k not in issues or kind!='DEBRIS':continue
                key=k,datetime.fromisoformat(epoch).timestamp()
                if key in wanted:pairs[key].add((a,b))
    rows=[]
    for key,original in wanted.items():
        options=pairs[key]
        rows.append(dict(id=key[0],time=key[1],frozen_found=original in options,unique=len(options),
            different_orbit=len({b[8:63] for a,b in options})>1,
            different_drag=len({a[53:61] for a,b in options})>1))
    print(Counter((r['frozen_found'],r['different_orbit'],r['different_drag']) for r in rows))
    with (root/'conflicts.json').open('x') as f:json.dump(rows,f)
if __name__=='__main__':run()
