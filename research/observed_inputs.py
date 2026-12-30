"""Explicitly restricted historical development replay."""
import json
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from sgp4.api import Satrec
from sgp4.conveniences import sat_epoch_datetime
from sgp4.io import verify_checksum
from research.exposure_replay import prefixes, H, FAMILIES, event, DAY, save, probes, sgp
from research.periodic_replay import histories

ROOT=Path('results/observed-inputs-v1')
PARENTS={'fengyun':'25730','cosmos1408':'13552','iridium':'24946','cosmos2251':'22675'}

def parents(issues):
    if (ROOT/'parents.json').exists():raise FileExistsError(ROOT)
    out={}
    for year in (2007,2009,2021):
        wanted={k.encode():g for g,k in PARENTS.items() if int(str(np.datetime64(int(issues[g]-120*DAY),'s'))[:4])==year}
        with ZipFile(f'data/raw/space-track/tle{year}.txt.zip') as z,z.open(f'tle{year}.txt') as f:
            for a in f:
                if a[:2]!=b'1 ' or a[2:7] not in wanted:continue
                g=wanted[a[2:7]]
                b=next(f)
                if b[:7]!=b'2 '+a[2:7]:continue
                pair=[s[:69].decode() for s in (a,b)]
                try:
                    verify_checksum(*pair)
                    t=sat_epoch_datetime(Satrec.twoline2rv(*pair)).timestamp()
                except ValueError:continue
                if issues[g]-128*DAY<t<issues[g]-119*DAY:out.setdefault(g,{})[t]=pair
    print({g:len(v) for g,v in out.items()},flush=True)
    (ROOT/'parents.json').write_text(json.dumps(out))

def run():
    ROOT.mkdir(exist_ok=False)
    rows=prefixes()
    issues={r['cloud']:r['issue'] for r in rows}
    print(issues,flush=True)
    ids=json.loads(Path('data/clean/index.json').read_text())
    assert set(ids.values())==set(PARENTS)
    bounds=[dict(id=k,cloud=g,issue=issues[g]+d*DAY) for k,g in ids.items() for d in (-106,10)]
    tracks,audit=histories({'development':bounds},True)
    (ROOT/'audit.json').write_text(json.dumps(audit))
    samples={}
    for k,(times,data) in tracks.items():
        g=ids[k]
        t0=issues[g]-120*DAY
        ts=[t for t in times if t>=t0]
        if not ts:continue
        pick={'first':ts[0]}
        for d in (30,60,120,150,210,300):
            t=min(ts,key=lambda t:abs(t-t0-d*DAY))
            if abs(t-t0-d*DAY)<=3*DAY:pick[str(d)]=t
        samples[k]=dict(cloud=g,start=t0,pairs={d:[t,data[t]] for d,t in pick.items()})
    (ROOT/'sample.json').write_text(json.dumps(samples))
    t=np.arange(-3240.,3240.1,15.)
    for h in H:
        for g in FAMILIES:
            folder=ROOT/f'{g}_{h}'
            folder.mkdir()
            pairs={}
            offsets={}
            for r in rows:
                if event(r['cloud'])!=g:continue
                k=r['id']
                center=r['issue']+h*DAY
                item=samples[k]['pairs'].get(str(120+h))
                if item:
                    offsets[k]=(item[0]-center)/DAY
                    pairs[k]=item[1]
            (folder/'offset.json').write_text(json.dumps(offsets))
            save(folder,'wide',np.array(list(pairs)),t,sgp(list(pairs.values()),center+t),probes(),512)
if __name__=='__main__':
    import sys
    if '--parents' in sys.argv:parents({r['cloud']:r['issue'] for r in prefixes()})
    else:run()

