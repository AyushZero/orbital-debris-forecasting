"""Matched external density x fragment A/m experiment with identical memory."""
from concurrent.futures import ProcessPoolExecutor
import json
import numpy as np
import torch
from research.cloud_cal_score import (OUT,BASE,Atmosphere,Climate,prepare_joint,load,
    gate,event,FOLDS,calibration,R,H,step_counts,solve)
from research.cloud_density import AREA


@torch.no_grad()
def run(task):
    panel,fold = task
    torch.set_num_threads(1)
    rows = [r for r in json.loads((BASE/f"{panel}.json").read_text()) if event(r["cloud"])==fold]
    env = Atmosphere()
    s,(j,f),x = prepare_joint(rows,env)
    env = Climate(env)
    nets,point = load(fold,[r["id"] for r in rows])
    weight = gate(s,x,env,j)
    def parameters(net):
        a,t,c = net(*x)
        return torch.stack([t.log(),c])
    tau,start = torch.stack([torch.lerp(parameters(a),parameters(b),weight)
                             for a,b in zip(nets,point)]).mean(0)
    _,long,*_ = calibration(env.days[j.numpy()])
    for h in H:
        k = np.array([i for i,r in enumerate(rows) if str(h) in r["targets"]])
        with np.load(BASE/f"{panel}_{h}d.npz") as data,np.load(OUT/f"{panel}_{fold}_{h}.npz") as prev:
            idx = prev["index"]
            assert data["ids"][idx].tolist()==[rows[i]["id"] for i in k]
            dt = s.new_tensor((data["times"][idx]-np.array([rows[i]["times"][-1] for i in k]))/86400)
        def forecast(multiplier):
            return solve(s[k],dt,env,(j[k],f[k]),None,AREA*multiplier[k],
                         tau[k].exp(),start[k],step_counts(panel)[h])
        np.savez(OUT/f"factor_{panel}_{fold}_{h}.npz",index=idx,
                 constant=forecast(torch.ones_like(long)),external=forecast(long.exp()))


if __name__=="__main__":
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(run,[(p,f) for p in ("sync","original") for f in FOLDS]))
