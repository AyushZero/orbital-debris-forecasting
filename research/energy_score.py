"""One locked comparison. Resample whole launches, keeping years together."""
from research.energy_fit import (ROOT,read,lock,np,torch,Path,digest,SOURCES,positions,load,
                                 summarize,error,save_csv,nets)
from research.energy_prepare import YEARS,Satrec,observed,transform

METHODS=("joint","phase","direct","unified","sgp4")


def issue():
    for name,value in read(ROOT/"plan.json")["files"].items():
        assert digest(Path(name))==value
    for manifest in ("panel","features-v2"):
        for name,value in read(ROOT/(manifest+".json")).items():
            assert digest(Path(name))==value
    rows=read(ROOT/"external-inputs.json")
    ids={r["id"] for r in rows}
    groups={r["cloud"] for r in rows}
    for source in SOURCES:
        data=read(ROOT/(source+".json"))
        assert ids.isdisjoint(r["id"] for r in data)
        assert groups.isdisjoint(r["cloud"] for r in data)
    assert len(rows)==len({(r["year"],r["id"],r["h"]) for r in rows})
    paths=[Path(__file__),ROOT/"plan.json",ROOT.parent/"cartesian-v1/weights.json",Path("research/energy_fit.py"),ROOT/"selected.json",ROOT/"external-inputs.json",
           ROOT/"validation-errors.json",*[ROOT/(source+".json") for source in SOURCES]]
    lock(ROOT/"freeze.json",dict(primary="joint",unit="launch",files={str(p):digest(p) for p in paths}))
    predictions=positions(rows,load(ROOT/"selected.json"))
    previous=positions(rows,nets(),True)
    output=[dict(id=r["id"],year=r["year"],h=r["h"],cloud=r["cloud"],epoch=r["epoch"],
                 per=600+250*r["x"][0],joint=p,phase=z,direct=r["direct"],unified=r["unified"],sgp4=r["sgp4"])
            for r,p,z in zip(rows,predictions,previous)]
    lock(ROOT/"issued.json",output)
    print(len(rows),len(ids),len(groups))


def intervals(rows):
    clouds=np.array([r["cloud"] for r in rows])
    groups=[np.flatnonzero(clouds==c) for c in sorted(set(clouds))]
    a,b=(np.array([r[m] for r in rows]) for m in ("joint","sgp4"))
    deltas=[]
    for trial in np.random.default_rng(323).integers(len(groups),size=(3000,len(groups))):
        i=np.concatenate([groups[j] for j in trial])
        deltas.append(np.median(a[i])-np.median(b[i]))
    wins=sum(np.median(a[i])<np.median(b[i]) for i in groups)
    print("launch wins",wins,len(groups),"95% median difference",np.quantile(deltas,[.025,.975]).round(3))


def score():
    path=ROOT/"issued.json"
    lock(ROOT/"seal.json",dict(predictions=digest(path),freeze=digest(ROOT/"freeze.json")))
    rows=read(path)
    labels={y:read(ROOT/f"labels-{y}.json") for y in YEARS}
    truth=transform([observed(Satrec.twoline2rv(*labels[r["year"]][r["id"]][str(r["h"])])) for r in rows])
    scores=[]
    for r,t in zip(rows,truth):
        assert t[0]==r["epoch"]
        scores.append(dict(r,**{m:error(r[m],t[1:4]/1000) for m in METHODS}))
    lock(ROOT/"external-errors.json",scores)
    save_csv(ROOT/"external-errors.csv",scores)
    summarize(scores,METHODS)
    for h in (7,30):
        intervals([r for r in scores if r["h"]==h])
    for lo,hi in ((0,445),(445,700),(700,4000)):
        print("perigee",lo,hi)
        summarize([r for r in scores if lo<=r["per"]<hi],METHODS)


if __name__=="__main__":
    torch.set_num_threads(1)
    issue()
    score()
