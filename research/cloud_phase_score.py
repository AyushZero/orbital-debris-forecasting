"""Matched neural ensembles, seed runs and inference-only peer controls."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import json
import numpy as np
import torch
from research.cloud_phase import (BASE,PREVIOUS,OUT,FOLDS,MODES,SEEDS,Joint,
                                   Companion,companions,event)
from research.cloud_joint import prepare_joint
from research.cloud_joint_env import Atmosphere,Climate
from research.cloud_density import integrate,decode
from research.cloud_panel import WINDOWS,save_csv


def restore(fold,mode,keys):
    path = PREVIOUS/f"{fold}.json" if mode=="cloud" else OUT/f"{fold}_{mode}.json"
    fit = json.loads(path.read_text())
    assert len(fit["nets"])==len(SEEDS) and set(keys).isdisjoint(fit["ids"])
    models = []
    for state in fit["nets"]:
        net = Companion() if mode in ("peer","both") else Joint()
        net.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in state.items()})
        models.append(net.eval())
    return models


def solve(s,d,env,index,nets,params,ctx,steps):
    area = params[:,:,0].log().mean(0).exp()
    tau,start = params[:,:,1:].mean(0).T
    density = [m.density for m in nets]
    shift = 0. if ctx is None else torch.stack([.2*m.effect(ctx).flatten().tanh() for m in nets]).mean(0)
    def correction(h,drivers):
        return torch.stack([f(h,drivers) for f in density]).mean(0)+shift
    z,valid = integrate(s,d,env,index,correction,area=area,tau=tau,initial_drag=start,steps=steps)
    p,v,ok = decode(z)
    # Preserve unwrapped mean argument of latitude, not just the endpoint.
    return np.column_stack((p,v,valid&ok&torch.isfinite(v).all(1),z[:,5],z[:,3]+z[:,4]))


@torch.no_grad()
def score(task):
    panel,fold = task
    torch.set_num_threads(1)
    env = Atmosphere()
    climate = Climate(env)
    rows = [r for r in json.loads((BASE/f"{panel}.json").read_text()) if event(r["cloud"])==fold]
    s,(j,f),x = prepare_joint(rows,env)
    peer,count = companions(rows,s,x)
    small,_ = companions(rows,s,x,5)
    shuffled = peer[torch.randperm(len(rows),generator=torch.Generator().manual_seed(905))]
    save_csv(OUT/f"{panel}_{fold}_support.csv",[dict(id=r["id"],cloud=r["cloud"],count=n)
        for r,n in zip(rows,count)])
    for mode in MODES:
        nets = restore(fold,mode,[r["id"] for r in rows])
        params = torch.stack([torch.stack(m(*x),1) for m in nets])
        for h in WINDOWS:
            k = [i for i,r in enumerate(rows) if str(h) in r["targets"]]
            with np.load(BASE/f"{panel}_{h}d.npz") as old:
                lookup = {key:i for i,key in enumerate(old["ids"])}
                b = [lookup[rows[i]["id"]] for i in k]
                times = old["times"]
            # Number of steps must match the earlier full-panel comparison.
            steps = step_counts(panel)[h]
            d = s.new_tensor((times[b]-np.array([rows[i]["times"][-1] for i in k]))/86400)
            args = (s[k],d,climate,(j[k],f[k]))
            ctx = peer[k] if mode in ("peer","both") else None
            states = dict(ensemble=solve(*args,nets,params[:,k],ctx,steps))
            if mode=="cloud":
                with np.load(PREVIOUS/f"{panel}_{h}d.npz") as old:
                    np.testing.assert_allclose(states["ensemble"][:,:8],old["joint"][b],atol=1e-6,rtol=1e-9)
            if h in (30,90,180):
                for seed,m in enumerate(nets):
                    states[f"seed{seed}"] = solve(*args,[m],params[seed:seed+1,k],ctx,steps)
                if mode=="both":
                    states["empty"] = solve(*args,nets,params[:,k],torch.zeros_like(peer[k]),steps)
                    states["five"] = solve(*args,nets,params[:,k],small[k],steps)
                    if panel=="sync":
                        states["shuffled"] = solve(*args,nets,params[:,k],shuffled[k],steps)
            np.savez(OUT/f"{panel}_{fold}_{mode}_{h}.npz",index=b,**states)
        print(panel,fold,mode,flush=True)


@lru_cache(None)
def step_counts(panel):
    rows = json.loads((BASE/f"{panel}.json").read_text())
    steps = {}
    for h in WINDOWS:
        t = np.array([r["times"][-1] for r in rows if str(h) in r["targets"]])
        with np.load(BASE/f"{panel}_{h}d.npz") as data:
            steps[h] = max(8,int(np.ceil(((data["times"]-t)/86400).max()*2)))
    return steps


if __name__=="__main__":
    with ProcessPoolExecutor(max_workers=4) as pool:
        list(pool.map(score,[(p,f) for p in ("sync","original") for f in FOLDS]))
