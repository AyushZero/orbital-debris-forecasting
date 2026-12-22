"""Post hoc inference-only consistency check using unchanged weights."""
import json
import numpy as np
import torch
from research.cloud_joint_score import (prepare_joint,restore,shared,forecast,Atmosphere,
    Climate,FOLDS,event,OUT,BASE,WINDOWS,save_csv)
from research.cloud_joint_audit import audit

DEST = OUT/"screened"


@torch.no_grad()
def screen(panel):
    DEST.mkdir(exist_ok=True)
    records = json.loads((BASE/f"{panel}.json").read_text())
    env = Atmosphere()
    climate = Climate(env)
    _,_,original = prepare_joint(records,env)
    s,(j,f),x = prepare_joint(records,env,screen=True)
    changed = (original[1]!=x[1]).any(1).numpy()
    folds = np.array([event(r["cloud"]) for r in records])
    controls = []
    fits = {}
    for fold in FOLDS:
        ids = np.where(changed & (folds==fold))[0]
        if not len(ids):
            continue
        nets = restore(fold,[records[i]["id"] for i in ids])
        params = torch.stack([torch.stack(net(*(v[ids] for v in x)),1) for net in nets])
        area = params[:,:,0].log().mean(0).exp()
        tau,start = params[:,:,1:].mean(0).T
        fits[fold] = ids,shared(nets),area,tau,start
        for k,i in enumerate(ids):
            controls.append(dict(id=records[i]["id"],fold=fold,prior_area=float(original[3][i]),
                screened_prior=float(x[3][i]),area=float(area[k]),tau=float(tau[k]),initial=float(start[k]),
                excluded=int((original[1][i]!=x[1][i]).sum())))
    print(panel,len(controls))
    if controls:
        save_csv(DEST/f"{panel}_changed.csv",controls)
    for h in WINDOWS:
        filename = f"{panel}_{h}d.npz"
        group = np.array([i for i,r in enumerate(records) if str(h) in r["targets"]])
        with np.load(OUT/filename) as old:
            data = {k:old[k] for k in ("ids","times","encoder","adaptive","sgp4","weather_fix","joint")}
        data["unscreened"] = data["joint"].copy()
        assert data["ids"].tolist()==[records[i]["id"] for i in group]
        d = s.new_tensor((data["times"]-np.array([records[i]["times"][-1] for i in group]))/86400)
        steps = max(8,int(np.ceil(float(d.max())*2)))
        for ids,net,area,tau,start in fits.values():
            k,b,a = np.intersect1d(group,ids,return_indices=True)
            if len(k):
                data["joint"][b] = forecast(s[k],d[b],climate,(j[k],f[k]),net,
                    area=area[a],tau=tau[a],initial_drag=start[a],steps=steps)
        np.savez_compressed(DEST/filename,**data)
    audit(panel,DEST,intervals_enabled=False)


if __name__=="__main__":
    torch.set_num_threads(1)
    for panel in ("original","sync"):
        screen(panel)
