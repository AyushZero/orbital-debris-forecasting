"""Freeze sub-300 km predictions before opening target positions."""
from research.prop_fit import (ROOT,A,B,Path,records,targets,read,lock,digest,save_csv,ARMS,
                               estimate,error,torch,np,Counter,FAIL)
from research.prop_epoch import estimate as epoch
from research.prop_dsgp import benchmark
from research.triad_fit import predict
from research.prop_arcs import RAW,csv

METHODS=("sgp4","dsgp4","esa","old_independent","old_numerical","old_hybrid",*ARMS)


def compare(rows):
    raw,esa=benchmark(rows)
    out=[dict(id=r["id"],uid=r["uid"],event=r["event"],h=r["h"],per=r["per"],
              sgp4=r["sgp4"],dsgp4=d if r["sgp4"] is not None else None,
              esa=m if r["sgp4"] is not None else None) for r,d,m in zip(rows,raw,esa)]
    for arm in ARMS:
        updated=estimate(rows,arm) if arm=="hybrid" else epoch(rows,arm)
        for o,p,q in zip(out,predict(rows,arm),updated):
            o["old_"+arm]=p
            o[arm]=q
    return out


def check():
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        cat={r["NORAD_CAT_ID"]:r["INTLDES"][:8] for r in csv.DictReader(f)}
    old=[r for folder in (A,B) for p in folder.glob("arcs-*.json") for r in read(p)]
    new=[r for p in ROOT.glob("arcs-*.json") for r in read(p)]
    assert {cat[r["id"]] for r in old}.isdisjoint(cat[r["id"]] for r in new)
    groups=[{cat[r["id"]] for r in new if r["split"]==s} for s in ("train","validation","test")]
    assert sum(map(len,groups))==len(set.union(*groups))
    for p,sha in read(ROOT/"train-plan.json")["files"].items():
        assert digest(Path(p))==sha
    files=[Path(__file__),Path("research/prop_epoch.py"),ROOT/"train-plan.json",A/"periodic.json",
           *[ROOT/(m+".json") for m in (*ARMS,"epoch-independent","epoch-numerical")],
           *ROOT.glob("geometry-*.json"),*ROOT.glob("arcs-*.json")]
    lock(ROOT/"freeze.json",dict(primary="hybrid",horizons=[1,3,7,30],penalty=FAIL,
                                  files={str(f):digest(f) for f in files}))


def report(rows):
    for h in (1,3,7,30):
        g=[r for r in rows if r["h"]==h]
        if g:
            a=np.array([[r[k] for k in METHODS] for r in g])
            print(h,len(g),np.median(a,axis=0).round(2),sum(a[:,-1]<a[:,0]),sum(a[:,0]==FAIL),flush=True)
            print("mean",a.mean(0).round(2))


if __name__=="__main__":
    torch.set_num_threads(1)
    check()
    rows=records("test")
    assert all("truth" not in r and r["per"]<300 for r in rows)
    out=compare(rows)
    lock(ROOT/"issued.json",out)
    lock(ROOT/"seal.json",dict(issued=digest(ROOT/"issued.json"),freeze=digest(ROOT/"freeze.json")))
    scores=[]
    for r,z in zip(out,targets(rows)):
        assert (r["uid"],r["h"])==(z["uid"],z["h"])
        scores.append(dict(r,**{k:error(r[k],z["truth"]) for k in METHODS}))
    lock(ROOT/"scores.json",scores)
    save_csv(ROOT/"scores.csv",scores)
    for old in (False,True):
        panel=[r for r in scores if (r["event"]=="2006-026")==old]
        print(Counter(r["event"] for r in panel),len(set(r["id"] for r in panel)))
        report(panel)
