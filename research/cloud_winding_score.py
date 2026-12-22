"""Evaluate frozen controls without exposing post-issue supervision."""
from concurrent.futures import ProcessPoolExecutor
import json
import numpy as np
import torch
from research.cloud_winding_train import OUT,VARIANTS,FOLDS,Joint,event,SEEDS,WINDOWS
from research.cloud_phase_score import BASE,Atmosphere,Climate,prepare_joint,solve,step_counts


@torch.no_grad()
def score(task):
    panel,fold = task
    torch.set_num_threads(1)
    env = Atmosphere()
    climate = Climate(env)
    rows = [r for r in json.loads((BASE/f"{panel}.json").read_text()) if event(r["cloud"])==fold]
    s,(j,f),x = prepare_joint(rows,env)
    for variant in VARIANTS:
        fit = json.loads((OUT/f"{fold}_{variant}.json").read_text())
        assert len(fit["nets"])==len(SEEDS) and set(fit["ids"]).isdisjoint(r["id"] for r in rows)
        nets = []
        for state in fit["nets"]:
            net = Joint()
            net.load_state_dict({key:s.new_tensor(v) for key,v in state.items()})
            nets.append(net.eval())
        params = torch.stack([torch.stack(net(*x),1) for net in nets])
        for h in WINDOWS:
            k = [i for i,r in enumerate(rows) if str(h) in r["targets"]]
            with np.load(BASE/f"{panel}_{h}d.npz") as old:
                lookup = {key:i for i,key in enumerate(old["ids"])}
                b = [lookup[rows[i]["id"]] for i in k]
                d = s.new_tensor((old["times"][b]-np.array([rows[i]["times"][-1] for i in k]))/86400)
            steps = step_counts(panel)[h]
            args = s[k],d,climate,(j[k],f[k])
            states = dict(ensemble=solve(*args,nets,params[:,k],None,steps))
            if h>=30:
                for seed,net in enumerate(nets):
                    states[f"seed{seed}"] = solve(*args,[net],params[seed:seed+1,k],None,steps)
                states["refined"] = solve(*args,nets,params[:,k],None,steps*2)
            np.savez(OUT/f"{panel}_{fold}_{variant}_{h}.npz",index=b,**states)
        print(panel,fold,variant,flush=True)


if __name__=="__main__":
    with ProcessPoolExecutor(max_workers=4) as pool:
        list(pool.map(score,[(p,f) for p in ("original","sync") for f in FOLDS]))
