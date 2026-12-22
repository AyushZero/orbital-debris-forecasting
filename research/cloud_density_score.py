"""Matched first-prefix and synchronized density experiments.

Primary comparison is learned vs memory at 30 days, same fixed A/m and
persistence weather. Keep all labels. Penalize exits and report paired coverage.
"""
import json
import numpy as np
import torch
from research.cloud_density_train import BASE,OUT,WINDOWS,SEEDS,event
from research.cloud_density import Density,Atmosphere,forecast,initial,R
from research.cloud_benchmark import errors,summary,geometry,save_csv,norm

PRIMARY = ("sgp4","adaptive","frozen","instant","memory","learned")


def restore(fold,keys,constant=False):
    from research.cloud_density_train import ConstantDensity
    suffix = "_constant" if constant else ""
    fit = json.loads((OUT/f"{fold}{suffix}.json").read_text())
    assert set(fit["ids"]).isdisjoint(keys)
    nets = []
    for state in fit["nets"]:
        net = ConstantDensity() if constant else Density()
        net.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in state.items()})
        nets.append(net.eval())
    return nets


def ensemble(nets):
    def correction(h,drv):
        return torch.stack([net(h,drv) for net in nets]).mean(0)
    return correction


@torch.no_grad()
def score(panel,refined=False):
    dest = OUT/"refined" if refined else OUT
    dest.mkdir(exist_ok=True)
    rows = json.loads((BASE/f"{panel}.json").read_text())
    s = initial([r["history"][-1] for r in rows])
    env = Atmosphere()
    j,frac = env.index(rows)
    folds = np.array([event(r["cloud"]) for r in rows])
    nets = {f:restore(f,[r["id"] for r in rows if event(r["cloud"])==f])
            for f in sorted(set(folds))}
    if refined:
        constants = {f:restore(f,[r["id"] for r in rows if event(r["cloud"])==f],True)
                     for f in nets}
    totals,clouds,details,checks = [],[],[],[]
    for h in WINDOWS:
        ids = [i for i,r in enumerate(rows) if str(h) in r["targets"]]
        group = [rows[i] for i in ids]
        old = np.load(BASE/f"{panel}_{h}d.npz")
        memory = np.load(BASE.parent/"cloud-memory-v1"/f"{panel}_{h}d.npz")
        assert old["ids"].tolist()==memory["ids"].tolist()==[r["id"] for r in group]
        times = old["times"]
        d = s.new_tensor((times-np.array([r["times"][-1] for r in group]))/86400)
        q,w = old["reference"][:,:3],old["reference"][:,3:]
        labels = np.array([r["cloud"] for r in group])
        states = dict(sgp4=old["sgp4"],adaptive=memory["adaptive"])
        steps = max(8,int(np.ceil(d.max().item()/(.5 if refined else 2))))
        args = (s[ids],d,env,(j[ids],frac[ids]))
        for mode in ("frozen","instant","memory"):
            states[mode] = forecast(*args,mode=mode,steps=steps)
        states["observed"] = forecast(*args,observed=True,steps=steps)
        multiplier = np.empty(len(ids))
        for fold,models in nets.items():
            b = np.where(folds[ids]==fold)[0]
            k = np.array(ids)[b]
            args = (s[k],d[b],env,(j[k],frac[k]))
            shared = ensemble(models)
            multiplier[b] = shared(R*(s[k,6]*(1-s[k,2])-1),env.drv[j[k]]).exp().numpy()
            variants = [("learned",shared),("learned_observed",shared)]
            if refined:
                variants.append(("constant",ensemble(constants[fold])))
            elif panel=="original":
                variants.extend((f"seed{seed}",models[seed]) for seed in SEEDS)
            for name,model in variants:
                if name not in states:
                    states[name] = np.empty((len(ids),8))
                states[name][b] = forecast(*args,model,steps=steps,observed=name=="learned_observed")
            if h in (30,90,180):
                for name,model in [("memory",None),("learned",shared)]:
                    if refined:
                        with np.load(OUT/f"{panel}_{h}d.npz") as previous:
                            fine = previous[name][b]
                    else:
                        fine = forecast(*args,model,steps=steps*2)
                    coarse = states[name][b]
                    good = (fine[:,6]*coarse[:,6]).astype(bool)
                    delta = norm(fine[good,:3]-coarse[good,:3])
                    checks.append(dict(h=h,fold=fold,model=name,n=good.sum(),
                        status_diff=(fine[:,6]!=coarse[:,6]).sum(),median=np.median(delta),
                        p99=np.percentile(delta,99),maximum=delta.max()))
        np.savez_compressed(dest/f"{panel}_{h}d.npz",ids=old["ids"],times=times,**states)
        data = {k:errors(y[:,:3],y[:,3:6],y[:,6].astype(bool),q,w) for k,y in states.items()}
        good = np.logical_and.reduce([~data[k]["failed"] for k in PRIMARY])
        target = initial([r["targets"][str(h)][1] for r in group])[:,5].numpy()
        for i,r in enumerate(group):
            details.append(dict(id=r["id"],h=h,cloud=r["cloud"],days=float(d[i]),
                multiplier=multiplier[i],**{k:e["km"][i] for k,e in data.items()},
                **{k+"_failed":int(e["failed"][i]) for k,e in data.items()},
                **{k+"_rate":(y[i,7]-target[i])*1440*180/np.pi if y[i,6] else ""
                   for k,y in states.items() if y.shape[1]==8 and panel=="original"}))
        for cloud in ["all","both2009",*sorted(set(labels))]:
            idx = (np.ones(len(ids),bool) if cloud=="all" else
                   np.isin(labels,["iridium","cosmos2251"]) if cloud=="both2009" else labels==cloud)
            for name,e in data.items():
                stats = summary(e,data["sgp4"]["km"],idx)
                valid = idx & ~e["failed"]
                key = dict(h=h,cloud=cloud,model=name)
                totals.append(dict(**key,**stats,
                    wins_memory=(e["km"][idx]<data["memory"]["km"][idx]).sum(),
                    multiplier=np.median(multiplier[idx]) if name=="learned" else "",
                    bias_deg_day=np.median((states[name][valid,7]-target[valid])*1440*180/np.pi)
                    if panel=="original" and states[name].shape[1]==8 and valid.any() else ""))
                if panel=="sync" and cloud!="all" and name in PRIMARY:
                    mask = idx&good
                    if mask.any():
                        clouds.append(dict(**key,available=idx.sum(),matched=mask.sum(),
                            **geometry(states[name][mask,:3],q[mask])))
        old.close()
        memory.close()
        print(panel,h,len(ids),good.sum(),flush=True)
    for label,records in [("summary",totals),("geometry",clouds),("scores",details),("checks",checks)]:
        if records:
            save_csv(dest/f"{panel}_{label}.csv",records)


if __name__=="__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--refined",action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(1)
    for panel in ("original","sync"):
        score(panel,args.refined)
