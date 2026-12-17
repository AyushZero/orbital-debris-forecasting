"""H24 diagnosis, keeping endpoint information separate from predictors."""
from collections import Counter
from unittest.mock import patch
from bisect import bisect_right
import numpy as np
from research.h23 import ROOT as OLD,source,h12,load,read,verify,save_csv,digest,seal,log,Path,timed
from research.h22_history import DAY,Satrec,predict,nearest
from research.h23_split import TRAIN,EXTERNAL

ROOT=Path("results/h24-v1")
GROUPS=("amc14","centaur","ariane","centaur14","titan","cz3c")
MIXED=("cosmos397","cosmos886")


def rtn(base,truth):
    e=base[:3]/np.linalg.norm(base[:3])
    n=np.cross(e,base[3:])
    n/=np.linalg.norm(n)
    return np.array([e,np.cross(n,e),n])@(truth[:3]-base[:3])


def audit():
    ROOT.mkdir(exist_ok=True)
    paths=[Path(__file__),OLD/"complete.json",OLD/"split.json",OLD/"validation/complete.json"]
    for p in paths[1:]:
        verify(p)
    src=source("H16")
    members=[r for r in load(src/"members.csv") if r["group"]=="meteor8"]
    with patch.object(h12,"OUT",src),patch.object(h12,"DAYS",[238]):
        tracks=h12.tracks(2025)
        status=h12.timing(2025,members,tracks)
    expected=load(OLD/"stress/folds/meteor8.csv")
    target={r["id"]:r for r in expected if int(r["day"])==238}
    assert {r["id"] for r in status if r["status"]=="matched"}==set(target)
    detail=[]
    for k,ref in target.items():
        tr=tracks[k]
        row=next(r for r in timed(tr,"meteor8",k,38,2025) if r["day"]==238)
        times=np.array(sorted(tr))
        t=row["origin"]
        u=times[nearest(times,t+30*DAY,DAY)]
        s,y=[Satrec.twoline2rv(*tr[v][:2]) for v in (t,u)]
        radial,along,normal=rtn(predict(s,y),predict(y,y))
        err=np.linalg.norm([radial,along,normal])
        np.testing.assert_allclose(err,float(ref["error"]),atol=1e-8)
        detail.append(dict(**row,epoch=u,radial=radial,along=along,normal=normal,
                           ratio=err/float(ref["full"]),**{k:ref[k] for k in ("full","average","support","compromise")}))
    summary=[]
    baseline=load(OLD/"data/meteor8.csv")
    for tag,b in [("238",detail),("same_objects",[r for r in baseline if r["id"] in target]),
                  ("other_dates",baseline)]:
        stats={}
        for k in ("age","ecc","perigee","bstar","median_b","err7","err30","rev28","error"):
            a=np.array([float(r[k]) for r in b])
            stats[k]=np.nanmedian(a) if np.isfinite(a).any() else ""
            stats[k+"_n"]=int(np.isfinite(a).sum())
        summary.append(dict(sample=tag,n=len(b),**stats))
    context=[]
    for panel in ("folds","external"):
        wins=load(OLD/"stress"/panel/"windows.csv")
        for d in sorted({int(r["day"]) for r in wins if r["start"] in ("28","38")}):
            b=[r for r in wins if int(r["day"])==d and r["method"]=="full"]
            context.append(dict(panel=panel,day=d,groups=len(b),mean_coverage=np.mean(
                [float(r["coverage"]) for r in b]),below80=sum(float(r["coverage"])<.8 for r in b)))
    geometry=[]
    for s in load(OLD/"split.csv"):
        g=s["group"]
        folder=OLD/"broad/train" if s["pool"] in EXTERNAL else TRAIN
        for year,path in ((2024,folder),(2025,OLD/"data")):
            verify(path/(g+".json"))
            rows=load(path/(g+".csv"))
            b=[r for r in rows if float(r["ecc"])>.1]
            if not b:
                continue
            stats={}
            for field in ("ecc","perigee","err7","err30","age"):
                a=np.array([float(r[field]) for r in b])
                stats[field]=np.nanmedian(a) if np.isfinite(a).any() else ""
                stats[field+"_n"]=int(np.isfinite(a).sum())
            geometry.append(dict(year=year,group=g,pool=s["pool"],total=len(rows),eccentric=len(b),
                 ids=len({r["id"] for r in b}),zero_b=sum(float(r["bstar"])==0 for r in b),**stats))
    for name,data in (("status",status),("meteor",detail),("context",context),("summary",summary),("support",geometry)):
        p=ROOT/(name+".csv")
        save_csv(p,data)
        paths.append(p)
    seal(ROOT/"audit.json",{p.as_posix():digest(p) for p in paths})
    log(f"H24b Meteor replayed and support audited. {dict(Counter(r['status'] for r in status))}")


if __name__=="__main__":
    audit()
