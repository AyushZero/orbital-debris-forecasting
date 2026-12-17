"""Check extra cutoff errors and sensitivity to small windows without changing models."""
from bisect import bisect_right
from unittest.mock import patch
from collections import defaultdict
import numpy as np
from research.h23 import ROOT,source,h12,load,verify,Path,seal,digest,save_csv,log
from research.h12_report import replay

DEST=ROOT/"validation"


def main():
    DEST.mkdir(exist_ok=True)
    verify(ROOT/"complete.json")
    verify(ROOT/"split.json")
    paths=[ROOT/"complete.json",Path(__file__)]
    checks=[]
    split=load(ROOT/"split.csv")
    for pool in dict.fromkeys(s["pool"] for s in split):
        with patch.object(h12,"OUT",source(pool)):
            tracks=h12.tracks(2025)
        epochs={k:sorted(v) for k,v in tracks.items()}
        for s in split:
            if s["pool"]!=pool:
                continue
            folder=ROOT/"stress"/("external" if s["fold"]=="external" else "folds")
            file=folder/(s["group"]+".csv")
            verify(file.with_suffix(".json"))
            rows=load(file)
            for r in rows:
                t=epochs[r["id"]]
                cutoff=h12.utc(2025)+86400*int(r["day"])
                i=bisect_right(t,cutoff)-1
                assert i>=2 and cutoff-t[i]<=3*86400 and t[i]-t[i-2]<=14*86400
                target=t[i]+30*86400
                j=bisect_right(t,target)
                r.update(origin=t[i],epoch=min(t[j-1:j+1],key=lambda v:abs(v-target)),sgp4=r["error"])
            checks.append(dict(group=s["group"],**replay(2025,rows,tracks)))
    sensitivity=[]
    for panel in ("folds","external"):
        data=load(ROOT/"stress"/panel/"windows.csv")
        sets=defaultdict(list)
        for r in data:
            start=int(r["start"])
            if start in (37,42):
                continue
            scope="extra" if start in (28,38) else "primary"
            for threshold in (1,10,20):
                if int(r["n"])>=threshold:
                    sets[scope,threshold,r["method"]].append(r)
        for (scope,n,method),b in sets.items():
            mins=defaultdict(list)
            for r in b:
                mins[r["group"],r["start"]].append(float(r["coverage"]))
            rates=[min(v) for v in mins.values()]
            sensitivity.append(dict(panel=panel,scope=scope,threshold=n,method=method,
                    schedules=len(rates),windows=len(b),minimum=np.mean(rates),worst=min(rates)))
    for name,data in (("replay",checks),("sensitivity",sensitivity)):
        path=DEST/(name+".csv")
        save_csv(path,data)
        paths.append(path)
    seal(DEST/"complete.json",{p.as_posix():digest(p) for p in paths})
    log(f"H23e Extra replay {sum(r['pairs'] for r in checks)} pairs, "
        f"max difference {max(r['max_error_difference_km'] for r in checks)} km. Small-window checks saved.")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()
