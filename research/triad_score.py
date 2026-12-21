"""Freeze the three methods and angular median before scoring event-held-out forecasts."""
from research.triad_fit import (ROOT,read,lock,torch,np,check,collect,YEARS,label,Path,
                                save_csv,digest,FAIL,ARMS,Counter)
from research.triad_periodic import candidates
from research.energy_fit import error

METHODS=("sgp4","median","independent","periodic","numerical","hybrid","blend")


def issue():
    check()
    plan=read(ROOT/"train-plan.json")
    for f,sha in plan["files"].items():
        assert digest(Path(f))==sha
    files=[Path(__file__),Path("research/triad_periodic.py"),ROOT/"validation-all.json",ROOT/"periodic.json",
           *[ROOT/(m+".json") for m in ARMS],*[ROOT/f"arcs-{y}.json" for y in YEARS]]
    lock(ROOT/"freeze.json",dict(primary="blend",threshold=445,penalty=FAIL,
                                 files={str(f):digest(f) for f in files}))
    test=collect("test")
    assert all("truth" not in r for r in test)
    records={r["uid"]:r for y in YEARS for r in read(ROOT/f"arcs-{y}.json") if r["split"]=="test"}
    print("origins",Counter(r["event"] for r in records.values()))
    out=candidates(test,records)
    assert len(out)==len({(r["id"],r["h"]) for r in out})
    lock(ROOT/"issued.json",out)


def report(rows):
    for name in ["all","low",*sorted({r["event"] for r in rows})]:
        print(name)
        for h in (1,3,7,30):
            g=[r for r in rows if r["h"]==h and (name=="all" or name==r["event"] or name=="low" and r["per"]<445)]
            if not g:
                continue
            a=np.array([[r[m] for m in METHODS] for r in g])
            print(h,len(g),np.median(a,axis=0).round(2),sum(a[:,-1]<a[:,0]),sum(a[:,0]==FAIL))


def score():
    lock(ROOT/"seal.json",dict(issued=digest(ROOT/"issued.json"),freeze=digest(ROOT/"freeze.json")))
    out=read(ROOT/"issued.json")
    data=label(collect("test"))
    scores=[]
    assert len(out)==len(data)
    for r,t in zip(out,data):
        assert (r["uid"],r["h"])==(t["uid"],t["h"])
        scores.append(dict(r,**{k:error(r[k],t["truth"]) for k in METHODS}))
    lock(ROOT/"test.json",scores)
    save_csv(ROOT/"test.csv",scores)
    report(scores)


if __name__=="__main__":
    torch.set_num_threads(1)
    issue()
    score()
