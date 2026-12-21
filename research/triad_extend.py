"""Disjoint extension; preserve the first test and all three fitted models."""
from research.triad_low import ROOT,OLD,YEARS,HOLD,read,lock,ProcessPoolExecutor
from research.triad_prepare import build,profile,Satrec,DAY,observed,transform,digest,Path
from research.triad_fit import (collect,label,reconstructed,fit,SEEDS,torch,np,tensors,valid,
                                predict,save_csv,Phase,FAIL,Counter)
from research.energy_fit import error


def prepare():
    with ProcessPoolExecutor(4) as pool:
        for year in YEARS:
            path=ROOT/f"geometry-{year}.json"
            if path.exists():
                continue
            data=[r for r in read(ROOT/f"arcs-{year}.json") if r["targets"]]
            data.sort(key=lambda r:r["day"])
            for block in sorted({(int(observed(Satrec.twoline2rv(*r["tle"][-1]))[0]//DAY)-i)//15 for r in data for i in range(1,16)}):
                profile(block*15)
            print(year,len(data),flush=True)
            rows=[r for g in pool.map(build,data,chunksize=4) for r in g]
            lock(path,rows)


def extra(split):
    out=[]
    seen=set()
    for year in YEARS:
        records={r["uid"]:r for r in read(ROOT/f"arcs-{year}.json") if r["split"]==split}
        init={k:reconstructed(r) for k,r in records.items()}
        for r in read(ROOT/f"geometry-{year}.json"):
            if r["split"]!=split:
                continue
            if split=="test" and (r["id"],r["h"]) in seen:
                continue
            seen.add((r["id"],r["h"]))
            out.append(dict(r,init=init[r["uid"]]))
    return out


def targets(rows):
    files={y:read(ROOT/f"labels-{y}.json") for y in YEARS}
    sats=[Satrec.twoline2rv(*files[r["year"]][r["uid"]][str(r["h"])]) for r in rows]
    for r,s,t in zip(rows,sats,transform([observed(z) for z in sats])):
        assert abs(t[0]-r["epoch"])<.0001 and str(s.satnum)==r["id"]
        r.update(truth=(t[1:4]/1000).tolist(),rate=(s.no_kozai-r["n"])*1440*r["axis"],accel=s.ndot*1440**2*r["axis"]*2)
    return rows


@torch.no_grad()
def updated(rows):
    models=[]
    for state in read(ROOT/"hybrid.json"):
        net=Phase("hybrid")
        net.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in state.items()})
        models.append(net.eval())
    x,b,d,p,u=tensors(valid(rows,"hybrid"),"hybrid")
    phase=torch.stack([m(x,b,d)[0] for m in models]).mean(0)
    a=(phase/p.norm(dim=1))[:,None]
    it=iter((p*a.cos()+u*a.sin()).tolist())
    return [next(it) if r["sgp4"] is not None else None for r in rows]


def run():
    prepare()
    base=[r for f in OLD.glob("arcs-*.json") for r in read(f)]
    add=[r for f in ROOT.glob("arcs-*.json") for r in read(f)]
    groups=[{r["id"] for r in base+add if r["split"]==s} for s in ("train","validation","test")]
    assert sum(map(len,groups))==len(set.union(*groups))
    assert all(r["event"] not in HOLD for r in base)
    extra_train=extra("train")
    print("additional",len(extra_train),len({r["id"] for r in extra_train}),sum(r["per"]<300 for r in extra_train))
    path=ROOT/"hybrid.json"
    if not path.exists():
        train=label(collect("train"))+targets(extra_train)
        models=[fit(train,"hybrid",seed) for seed in SEEDS]
        lock(path,[{k:v.tolist() for k,v in m.state_dict().items()} for m in models])
    files=[path,Path(__file__),Path("research/triad_low.py"),OLD/"hybrid.json",*[ROOT/f"geometry-{y}.json" for y in YEARS]]
    lock(ROOT/"freeze.json",dict(primary="updated",files={str(p):digest(p) for p in files}))
    for split in ("validation","test"):
        rows=extra(split)
        if not rows:
            continue
        out=[dict(uid=r["uid"],id=r["id"],event=r["event"],h=r["h"],sgp4=r["sgp4"],original=a,updated=b)
             for r,a,b in zip(rows,predict(rows,"hybrid"),updated(rows))]
        lock(ROOT/(split+"-issued.json"),out)
        methods=("sgp4","original","updated")
        scores=[dict(r,**{m:error(r[m],t["truth"]) for m in methods}) for r,t in zip(out,targets(rows))]
        save_csv(ROOT/(split+".csv"),scores)
        print(split,Counter(r["event"] for r in scores))
        for h in (1,3,7,30):
            g=[r for r in scores if r["h"]==h]
            if g:
                print(h,len(g),np.median([[r[m] for m in methods] for r in g],axis=0).round(2),
                      sum(r["updated"]<r["sgp4"] for r in g),sum(r["sgp4"]==FAIL for r in g))


if __name__=="__main__":
    torch.set_num_threads(1)
    run()
