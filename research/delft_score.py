"""Evaluate new forecasts with matched epochs, preserving missing-track counts."""
from research.delft_fit import (read,ROOT,OLD,A,B,setup,apply,choose,ARMS,METHODS,records,
                                targets,error,torch,np,lock,reconstructed,context,RAW,csv,FAIL)
from research.triad_survival import dated
from research.triad_fit import digest,save_csv,Path
from research.delft_laser import jobs_for_march,range_error,site,coordinates
from research.triad_forecast import arc


def issue(rows,arcs):
    params=read(ROOT/"models.json")
    assert all("truth" not in r for r in rows)
    setup(rows,arcs)
    for m in ARMS:
        apply(rows,m,params[m])
    out=[]
    for r in rows:
        m=choose(r,params["gate"])
        out.append(dict(uid=r["uid"],id=r["id"],h=r["h"],event=r["event"],per=r["per"],
                        choice=m,adaptive=r[m],**{k:r[k] for k in METHODS[:-1]}))
    return out


def report(scores):
    print(METHODS)
    for h in (1,3,7,30):
        g=[r for r in scores if r["h"]==h and r["per"]<300]
        if not g:
            continue
        e=np.array([[r[m] for m in METHODS] for r in g])
        print(h,len(g),np.median(e,axis=0).round(2),"wins",(e<e[:,:1]).sum(0),flush=True)


def score(rows,out,name):
    scored=[]
    for r,o in zip(targets(rows),out,strict=True):
        assert (o["uid"],o["h"])==(r["uid"],r["h"])
        scored.append(dict(o,**{k:error(o[k],r["truth"]) for k in METHODS}))
    save_csv(ROOT/(name+".csv"),scored)
    report(scored)


def validation():
    arcs={r["uid"]:r for folder in (A,B,OLD) for f in folder.glob("arcs-*.json")
          for r in read(f) if r["split"]=="validation"}
    rows=[r for r in records("validation") if r["per"]<300]
    score(rows,issue(rows,arcs),"validation")


def freeze():
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        cat={r["NORAD_CAT_ID"]:r["INTLDES"][:8] for r in csv.DictReader(f)}
    used={cat[r["id"]] for folder in (A,B,OLD) for f in folder.glob("arcs-*.json") for r in read(f)}
    arcs={r["uid"]:r for f in sorted(ROOT.glob("arcs-*.json")) for r in read(f)}
    assert used.isdisjoint(r["event"] for r in arcs.values())
    assert all(cat[r["id"]]==r["event"] and r["split"]=="test" for r in arcs.values())
    files=[*Path("research").glob("delft_*.py"),*ROOT.glob("geometry-*.json"),*ROOT.glob("arcs-*.json"),
           ROOT/"models.json",ROOT/"density.json",ROOT/"march.json",A/"survival-net.json",OLD/"freeze.json"]
    lock(ROOT/"freeze.json",dict(primary="hybrid",penalty=FAIL,files={str(p):digest(p) for p in files}))
    rows=[]
    for f in sorted(ROOT.glob("geometry-*.json")):
        for r in read(f):
            rec=arcs[r["uid"]]
            rows.append(dict(r,pair=rec["tle"][-1],init=reconstructed(rec),source=ROOT.name))
    out=issue(rows,arcs)
    lock(ROOT/"issued.json",out)
    jobs=jobs_for_march()
    march=read(ROOT/"march.json")
    histories={}
    for r,(pairs,d,h,k,day,*_) in zip(march,jobs,strict=True):
        assert r["uid"]==f"{k}-{day}-{h}" and r["pair"]==pairs[-1]
        histories[r["uid"]]=arc(pairs,[d])
    laser=issue(march,histories)
    lock(ROOT/"laser-issued.json",laser)
    estimates={uid:context(rec)[-2:] for uid,rec in arcs.items()}
    lock(ROOT/"lifetime.json",estimates)
    score(rows,out,"test")
    sites=coordinates()
    scores=[]
    for o,(*_,station,tx,tof) in zip(laser,jobs,strict=True):
        a,b=site(sites[station],tx),site(sites[station],tx+tof)
        scores.append(dict(o,**{k:range_error(o[k],a,b,tof) for k in METHODS}))
    save_csv(ROOT/"laser.csv",scores)
    report(scores)
    data=dated(arcs.values())
    for r in data:
        tau,width=estimates[r["uid"]]
        r["p"]=1/(1+np.exp((tau-np.log(r["h"]))/width))
    save_csv(ROOT/"decay.csv",data)
    for h in (1,3,7,30):
        p,y=np.array([[r["p"],r["decayed"]] for r in data if r["h"]==h]).T
        print(h,len(y),y.sum(),p.mean(),((p-y)**2).mean())


if __name__=="__main__":
    import sys
    torch.set_num_threads(1)
    if "--test" in sys.argv:
        freeze()
    else:
        validation()
