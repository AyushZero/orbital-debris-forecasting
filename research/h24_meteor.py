"""Retrospective propagation sensitivity, never imported by predictors."""
from unittest.mock import patch
from collections import defaultdict
import numpy as np
from research.h24_audit import (ROOT,OLD,Path,load,read,seal,digest,verify,save_csv,source,
    h12,Satrec,predict,rtn,nearest,DAY,log)
from research.rolling_sgp4 import clone


def main():
    verify(ROOT/"audit.json")
    weather=read(h12.CLEAN/"weather.json")
    inputs=[ROOT/"audit.json",Path(__file__),h12.CLEAN/"weather.json"]
    base=h12.utc(2025)
    windows=[]
    for d in (228,238,248):
        for band,a,b in (("known",-10,-3),("excluded",-3,0),("future",0,7),("future_late",7,28)):
            flux,ap=np.mean([weather[str(int(base/DAY)+d+t)][:2] for t in range(a,b)],axis=0)
            windows.append(dict(day=d,period=band,flux=flux,ap=ap))
    results=[]
    for pool in ("H16","H20"):
        src=source(pool)
        with patch.object(h12,"OUT",src):
            tracks=h12.tracks(2025)
        for g in read(src/"selected.json")["groups"]:
            p=OLD/"stress/folds"/(g+".csv")
            verify(p.with_suffix(".json"))
            inputs.append(p)
            for r in load(p):
                d=int(r["day"])
                if d not in (228,238,268,278):
                    continue
                tr=tracks[r["id"]]
                times=np.array(sorted(tr))
                i=np.searchsorted(times,base+d*DAY,side="right")-1
                j=nearest(times,times[i]+30*DAY,DAY)
                s,y=[Satrec.twoline2rv(*tr[t][:2]) for t in (times[i],times[j])]
                truth=predict(y,y)
                b=np.median([Satrec.twoline2rv(*tr[t][:2]).bstar for t in
                      times[np.searchsorted(times,times[i]-14*DAY):i+1]])
                raw=predict(s,y)
                dr,da,dn=rtn(raw,truth)
                err=np.linalg.norm(raw[:3]-truth[:3])
                assert abs(float(r["error"])-err)<1e-7
                row=dict(group=g,day=d,id=r["id"],error=err,along=da,radial=dr,normal=dn,
                         fraction=abs(da)/max(err,1e-10),covered=int(err<=float(r["full"])))
                for label,value in (("median",b),("zero",0.)):
                    alt=predict(clone(s,value),y)
                    row[label]=np.linalg.norm(alt[:3]-truth[:3]) if alt is not None else np.nan
                results.append(row)
    summaries=[]
    for g in ("meteor8","other"):
        for d in (228,238,268,278):
            b=[r for r in results if (r["group"]=="meteor8")==(g=="meteor8") and r["day"]==d]
            if b:
                summaries.append(dict(group=g,day=d,n=len(b),positive=np.mean([r["along"]>0 for r in b]),
                    **{k:np.nanmedian([r[k] for r in b]) for k in ("error","median","zero","fraction")},
                    **{k+"_wins":sum(r[k]<r["error"] for r in b) for k in ("median","zero")}))
    for name,rows in (("weather",windows),("sensitivity",results),("direction",summaries)):
        path=ROOT/(name+".csv")
        save_csv(path,rows)
        inputs.append(path)
    seal(ROOT/"meteor.json",{p.as_posix():digest(p) for p in inputs})
    log("H24b.2 Retrospective flux, signed directions and B-star sensitivity saved separately.")


if __name__=="__main__":
    main()
