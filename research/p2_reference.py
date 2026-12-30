"""Fresh replay from allow-listed development GP. Audit frozen prefix conflict exposure."""
from pathlib import Path
import json
import numpy as np
from research.p1_replay import prefixes,DAY,H,FAMILIES,probes,sgp,save,event,LAUNCH
from research.periodic_replay import histories

REF=Path('results/p2-reference-v1')

def run(out=REF):
    rows=prefixes()
    cuts={r['cloud']:r['issue'] for r in rows}
    ids=json.loads(Path('data/clean/index.json').read_text())
    if set(ids.values())!=set(LAUNCH) or len(ids)!=5896:raise ValueError('Scope')
    out.mkdir(exist_ok=False)
    bounds=[dict(id=k,cloud=g,issue=cuts[g]+d*DAY) for k,g in ids.items() for d in (0,9)]
    tracks,audit=histories({'development':bounds},True)
    issued={r['id'] for r in rows}
    mismatches={}
    for r in rows:
        k=r['id']
        times,data=tracks[k]
        missing=[t for t,p in zip(r['times'],r['history'],strict=True) if data.get(t)!=tuple(p)]
        if missing:mismatches[k]=missing
    (out/'audit.json').write_text(json.dumps(dict(archive=audit,mismatches=mismatches)))
    print('prefix discrepancies',len(mismatches),flush=True)
    for g in FAMILIES:
        keys=[k for k in ids if event(ids[k])==g and k in tracks]
        cut=cuts[ids[keys[0]]]
        assert all(cuts[ids[k]]==cut for k in keys)
        extra={}
        for k in keys:
            times,data=tracks[k]
            before=[t for t in times if cut-14*DAY<=t<=cut]
            if before and k not in issued:extra[k]=data[before[-1]]
        for h in H:
            folder=out/f'{g}_{h}'
            folder.mkdir()
            ref={}
            offsets={}
            center=cut+h*DAY
            for k in keys:
                times,data=tracks[k]
                if not times:continue
                t=min(times,key=lambda v:abs(v-center))
                if abs(t-center)<=3*DAY:
                    ref[k]=data[t]
                    offsets[k]=(t-center)/DAY
            (folder/'offset.json').write_text(json.dumps(offsets))
            for model,pairs in [('all',ref),('extra',extra)]:
                t=np.arange(-3240.,3240.1,15)
                save(folder,model,np.array(list(pairs)),t,sgp(list(pairs.values()),center+t),probes(),512)
            tight={k:p for k,p in ref.items() if abs(offsets[k])<=.25 and k in issued}
            t=np.arange(-3240.,3240.1,5)
            grid=probes()[np.arange(48)*4+np.arange(48)%4]
            save(folder,'fine',np.array(list(tight)),t,sgp(list(tight.values()),center+t),grid,1024)
if __name__=='__main__':run()
