"""Compare archived controls and memory variants on identical endpoints."""
import json
import numpy as np
import torch
from research.cloud_memory_train import BASE,OUT,MODES,SEEDS,WINDOWS
from research.cloud_memory import inputs,event,Memory,evolve
from research.cloud_benchmark import errors,summary,geometry,save_csv

CONTROLS = ("sgp4","median_star","trend","transfer","msis","checked")


@torch.no_grad()
def parameters(records,x,a):
    result = {mode:x.new_empty((len(SEEDS),len(x),3)) for mode in MODES}
    for fold in sorted({event(r["cloud"]) for r in records}):
        fit = json.loads((OUT/f"{fold}.json").read_text())
        j = [k for k,r in enumerate(records) if event(r["cloud"])==fold]
        assert set(fit["ids"]).isdisjoint(records[k]["id"] for k in j)
        X = ((x[j]-x.new_tensor(fit["mu"]))/x.new_tensor(fit["sd"])).clamp(-4,4)
        for mode in MODES:
            net = Memory(mode)
            assert len(fit["nets"][mode])==len(SEEDS)
            for seed,weights in enumerate(fit["nets"][mode]):
                net.load_state_dict({k:x.new_tensor(v) for k,v in weights.items()})
                result[mode][seed,j] = net(X,a[j])
    return result


def score(panel):
    records = json.loads((BASE/f"{panel}.json").read_text())
    s,x,a = inputs(records)
    fits = parameters(records,x,a)
    # Average ODE parameters once per prefix, never average wrapped positions.
    models = {k:v.mean(0) for k,v in fits.items()}
    # Post hoc control: change only the relaxation time on the adaptive fit.
    matched = models["adaptive"].clone()
    matched[:,2] = models["shared"][:,2]
    models["swap_tau"] = matched
    models["fixed"] = torch.stack((a[:,0],a[:,0],torch.ones_like(a[:,0])),1)
    for mode,values in fits.items():
        for seed,z in enumerate(values):
            models[f"{mode}_{seed}"] = z
    save_csv(OUT/f"{panel}_params.csv",[
        dict(id=r["id"],cloud=r["cloud"],start=float(z[0]),end=float(z[1]),
             tau=float(z[2]),shared_tau=float(models["shared"][i,2]))
        for i,(r,z) in enumerate(zip(records,models["adaptive"]))])
    totals,clouds,individual = [],[],[]
    for h in WINDOWS:
        old = np.load(BASE/f"{panel}_{h}d.npz")
        j = [i for i,r in enumerate(records) if str(h) in r["targets"]]
        assert old["ids"].tolist()==[records[i]["id"] for i in j]
        t = old["times"]
        d = s.new_tensor((t-np.array([records[i]["times"][-1] for i in j]))/86400)
        q,w = old["reference"][:,:3],old["reference"][:,3:]
        labels = np.array([records[i]["cloud"] for i in j])
        states = {k:old[k] for k in CONTROLS}
        for name,z in models.items():
            states[name] = np.column_stack(evolve(s[j],d,z[j]))
        primary = [*CONTROLS,"fixed",*MODES,"swap_tau"]
        np.savez_compressed(OUT/f"{panel}_{h}d.npz",ids=old["ids"],times=t,
                            **{k:states[k] for k in ["fixed",*MODES,"swap_tau"]})
        data = {k:errors(y[:,:3],y[:,3:6],y[:,6].astype(bool),q,w) for k,y in states.items()}
        common = np.logical_and.reduce([~data[k]["failed"] for k in primary])
        for i,key in enumerate(old["ids"]):
            individual.append(dict(id=key,cloud=labels[i],h=h,days=float(d[i]),
                **{k:data[k]["km"][i] for k in primary},
                **{k+"_phase":data[k]["phase_deg"][i] if not data[k]["failed"][i] else ""
                   for k in primary}))
        for cloud in ["all","both2009",*sorted(set(labels))]:
            idx = (np.ones(len(j),bool) if cloud=="all" else
                   np.isin(labels,["iridium","cosmos2251"]) if cloud=="both2009" else labels==cloud)
            for name,e in data.items():
                stats = summary(e,data["sgp4"]["km"],idx)
                good = idx & ~e["failed"]
                phase = e["phase_deg"][good]
                totals.append(dict(h=h,cloud=cloud,model=name,**stats,
                    signed_phase=np.median(phase),over90=np.mean(abs(phase)>90),
                    wins_shared=int((e["km"][idx]<data["shared"]["km"][idx]).sum())))
                if panel=="sync" and cloud!="all" and name in primary:
                    mask = idx & common
                    clouds.append(dict(h=h,cloud=cloud,model=name,available=idx.sum(),
                        matched=mask.sum(),**geometry(states[name][mask,:3],q[mask])))
        old.close()
    save_csv(OUT/f"{panel}_summary.csv",totals)
    save_csv(OUT/f"{panel}_scores.csv",individual)
    if clouds:
        save_csv(OUT/"geometry.csv",clouds)


if __name__=="__main__":
    torch.set_num_threads(1)
    for panel in ("original","sync"):
        score(panel)
