"""Frozen, event-excluded comparison on three historical collisions."""
from research.decay_fit import (ROOT,OLD,ACCIDENT,read,lock,np,torch,Path,digest,
                                predict,development,summarize,save_csv,error,features)
from research.decay_inventory import EVENTS
from research.energy_prepare import (inventory,history,DAY,Satrec,observed,transform,
                                     reference,ProcessPoolExecutor,profile)


def prepare(rec):
    hs=sorted(rec["epochs"],key=int)
    x=history(rec)
    days=[(rec["epochs"][h]-rec["origin"])/DAY for h in hs]
    rows=features(x,days)
    sat=Satrec.twoline2rv(*rec["tle"][-1])
    for r,h in zip(rows,hs):
        t=rec["epochs"][h]
        ref,code=reference(sat,t)
        r.update(id=rec["id"],year=rec["year"],h=int(h),event=rec["cloud"],epoch=t,
                 sgp4=None if code else ref[:3].tolist())
    return rows


def issue():
    choice=read(ROOT/"choice.json")["arm"]
    training,validation=development()
    excluded={r["id"] for r in training+validation}
    records=list(inventory(ROOT,EVENTS,"external"))
    assert excluded.isdisjoint(r["id"] for r in records)
    assert all("labels" not in r for r in records)
    for p,v in read(ROOT/"plan.json")["files"].items():
        assert digest(Path(p))==v
    files=[ROOT/(n+".json") for n in ("plan","choice","control",choice,"inputs-2008","inputs-2019")]
    files.extend([Path(__file__),Path("research/energy_prepare.py"),Path("research/decay_inventory.py")])
    lock(ROOT/"freeze.json",dict(primary=choice,files={str(p):digest(p) for p in files}))
    for block in sorted({(int(r["origin"]//DAY)-i)//15 for r in records for i in range(1,16)}):
        profile(block*15)
    with ProcessPoolExecutor(4) as pool:
        rows=[r for batch in pool.map(prepare,records,chunksize=3) for r in batch]
    # Old development objects in the two collision clouds are retrospective.
    for year,name in ((2022,"later"),(2024,"modern")):
        for r in read(OLD/(name+".json")):
            if r["cloud"] in ACCIDENT and r["split"]=="validation":
                assert r["id"] not in excluded
                r.pop("truth")
                rows.append(dict(r,year=year,event="2009-collision",epoch=r["origin"]+r["days"]*DAY))
    assert len(rows)==len({(r["id"],r["year"],r["h"]) for r in rows})
    preds=[dict(id=r["id"],year=r["year"],h=r["h"],epoch=r["epoch"],event=r["event"],
                per=600+250*r["x"][0],sgp4=r["sgp4"],control=a,selected=b)
           for r,a,b in zip(rows,predict(rows,"control"),predict(rows,choice))]
    lock(ROOT/"issued.json",preds)


def score():
    lock(ROOT/"seal.json",dict(issued=digest(ROOT/"issued.json"),freeze=digest(ROOT/"freeze.json")))
    rows=read(ROOT/"issued.json")
    truth={(y,r["id"],r["h"]):r["truth"] for y,n in ((2022,"later"),(2024,"modern"))
           for r in read(OLD/(n+".json")) if r["cloud"] in ACCIDENT and r["split"]=="validation"}
    for y in EVENTS:
        labels=read(ROOT/f"labels-{y}.json")
        subset=[r for r in rows if r["year"]==y]
        points=transform([observed(Satrec.twoline2rv(*labels[r["id"]][str(r["h"])])) for r in subset])
        for r,t in zip(subset,points):
            assert t[0]==r["epoch"]
            truth[y,r["id"],r["h"]]=t[1:4]/1000
    methods=("selected","control","sgp4")
    scores=[dict(r,**{m:error(r[m],truth[r["year"],r["id"],r["h"]]) for m in methods}) for r in rows]
    lock(ROOT/"errors.json",scores)
    save_csv(ROOT/"errors.csv",scores)
    for event in sorted(set(r["event"] for r in scores)):
        group=[r for r in scores if r["event"]==event]
        print(event,len(set(r["id"] for r in group)),sum(r["per"]<445 for r in group))
        summarize(group,methods)


if __name__=="__main__":
    torch.set_num_threads(1)
    issue()
    score()
