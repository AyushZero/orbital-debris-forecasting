"""Matched area-only evaluation. Earlier density and adaptive models for context."""
import json
import numpy as np
import torch
from research.cloud_area import BASE,OUT,MEDIAN,prepare
from research.cloud_area_train import event,restore,SEEDS,WINDOWS
from research.cloud_density import Atmosphere,forecast,OUT as DENSITY
from research.cloud_benchmark import errors,summary,geometry,save_csv

PRIMARY = ("sgp4","fixed","density","adaptive","prior","direct","encoder")


@torch.no_grad()
def score(panel):
    records = json.loads((BASE/f"{panel}.json").read_text())
    env = Atmosphere()
    s,(j,f),x = prepare(records,env)
    areas = s.new_zeros((len(SEEDS),len(s)))
    for fold in sorted({event(r["cloud"]) for r in records}):
        k = [i for i,r in enumerate(records) if event(r["cloud"])==fold]
        for seed,net in enumerate(restore(fold,[records[i]["id"] for i in k])):
            areas[seed,k] = net(*(v[k] for v in x))
    assert (areas>0).all()
    estimates = dict(prior=torch.full_like(x[-1],MEDIAN),direct=x[-1],encoder=areas.log().mean(0).exp())
    if panel=="original":
        estimates.update({f"seed{k}":v for k,v in enumerate(areas)})
    else:
        # Only synchronized prefixes have a common information cutoff.
        rng = np.random.default_rng(405)
        shuffled = estimates["encoder"].clone()
        for cloud in sorted({r["cloud"] for r in records}):
            k = [i for i,r in enumerate(records) if r["cloud"]==cloud]
            shuffled[k] = estimates["encoder"][rng.permutation(k)]
        estimates["shuffled"] = shuffled
    save_csv(OUT/f"{panel}_area.csv",[dict(id=r["id"],cloud=r["cloud"],
        **{name:float(v[i]) for name,v in estimates.items()}) for i,r in enumerate(records)])
    totals,clouds,rows = [],[],[]
    for h in WINDOWS:
        ids = [i for i,r in enumerate(records) if str(h) in r["targets"]]
        group = [records[i] for i in ids]
        old = np.load(BASE/f"{panel}_{h}d.npz")
        prev = np.load(DENSITY/"refined"/f"{panel}_{h}d.npz")
        assert old["ids"].tolist()==prev["ids"].tolist()==[r["id"] for r in group]
        assert np.array_equal(old["times"],prev["times"])
        d = s.new_tensor((old["times"]-np.array([r["times"][-1] for r in group]))/86400)
        labels = np.array([r["cloud"] for r in group])
        q,w = old["reference"][:,:3],old["reference"][:,3:]
        states = dict(sgp4=old["sgp4"],fixed=prev["memory"],density=prev["learned"],
                      adaptive=prev["adaptive"])
        steps = max(8,int(np.ceil(d.max().item()/.5)))
        for name,v in estimates.items():
            states[name] = forecast(s[ids],d,env,(j[ids],f[ids]),area=v[ids],steps=steps)
        np.savez_compressed(OUT/f"{panel}_{h}d.npz",ids=old["ids"],times=old["times"],
                            **{k:states[k] for k in estimates})
        data = {k:errors(y[:,:3],y[:,3:6],y[:,6].astype(bool),q,w) for k,y in states.items()}
        common = np.logical_and.reduce([~data[k]["failed"] for k in PRIMARY])
        for i,r in enumerate(group):
            rows.append(dict(id=r["id"],h=h,cloud=r["cloud"],days=float(d[i]),
                **{k:e["km"][i] for k,e in data.items()},
                **{k+"_failed":int(e["failed"][i]) for k,e in data.items()}))
        for cloud in ["all","both2009",*sorted(set(labels))]:
            idx = (np.ones(len(ids),bool) if cloud=="all" else
                   np.isin(labels,["iridium","cosmos2251"]) if cloud=="both2009" else labels==cloud)
            for name,e in data.items():
                key = dict(h=h,cloud=cloud,model=name)
                totals.append(dict(**key,**summary(e,data["sgp4"]["km"],idx),
                    wins_fixed=(e["km"][idx]<data["fixed"]["km"][idx]).sum(),
                    wins_direct=(e["km"][idx]<data["direct"]["km"][idx]).sum()))
                if panel=="sync" and cloud!="all" and name in PRIMARY:
                    for cohort,mask in [("all_models",idx&common),
                            ("fixed_encoder",idx&~data["fixed"]["failed"]&~data["encoder"]["failed"])]:
                        if cohort=="fixed_encoder" and name not in ("fixed","encoder"):
                            continue
                        if mask.any():
                            clouds.append(dict(**key,cohort=cohort,available=idx.sum(),matched=mask.sum(),
                                **geometry(states[name][mask,:3],q[mask])))
        old.close()
        prev.close()
        print(panel,h,len(ids),common.sum(),flush=True)
    for label,items in [("summary",totals),("scores",rows),("geometry",clouds)]:
        if items:
            save_csv(OUT/f"{panel}_{label}.csv",items)


if __name__=="__main__":
    torch.set_num_threads(1)
    for panel in ("original","sync"):
        score(panel)
