"""Paired parent-stratified intervals and learned context-only ablation."""
import csv
import json
import numpy as np
import torch
from research.cloud_area import BASE,OUT,prepare
from research.cloud_area_train import event,restore
from research.cloud_density import Atmosphere,forecast
from research.cloud_benchmark import errors,summary,save_csv


def read(name):
    with (OUT/name).open() as stream:
        return list(csv.DictReader(stream))


@torch.no_grad()
def run():
    torch.set_num_threads(1)
    rng = np.random.default_rng(306)
    records = json.loads((BASE/"original.json").read_text())
    env = Atmosphere()
    s,(j,f),x = prepare(records,env)
    areas = s.new_zeros(len(s))
    for fold in sorted({event(r["cloud"]) for r in records}):
        k = [i for i,r in enumerate(records) if event(r["cloud"])==fold]
        nets = restore(fold,[records[i]["id"] for i in k],context_only=True)
        areas[k] = torch.stack([net(*(v[k] for v in x)) for net in nets]).log().mean(0).exp()
    rows = read("original_scores.csv")
    results,stats,detail = [],[],[]
    for h in (30,90,180):
        subset = [r for r in rows if int(r["h"])==h]
        ids = [i for i,r in enumerate(records) if str(h) in r["targets"]]
        with np.load(BASE/f"original_{h}d.npz") as old:
            assert old["ids"].tolist()==[r["id"] for r in subset]==[records[i]["id"] for i in ids]
            q,w = old["reference"][:,:3],old["reference"][:,3:]
        d = s.new_tensor([float(r["days"]) for r in subset])
        y = forecast(s[ids],d,env,(j[ids],f[ids]),area=areas[ids],steps=max(8,int(np.ceil(float(d.max())/.5))))
        data = errors(y[:,:3],y[:,3:6],y[:,6].astype(bool),q,w)
        for i,r in enumerate(subset):
            r["context"] = data["km"][i]
            detail.append(dict(id=r["id"],cloud=r["cloud"],h=h,area=float(areas[ids[i]]),
                               km=r["context"],failed=int(data["failed"][i])))
        names = ["encoder","context","direct","fixed","sgp4","density","adaptive"]
        e = np.array([[float(r[k]) for k in names] for r in subset])
        labels = np.array([r["cloud"] for r in subset])
        for cloud in ("all","fengyun","cosmos1408","both2009"):
            parents = sorted(set(labels)) if cloud=="all" else (
                ["iridium","cosmos2251"] if cloud=="both2009" else [cloud])
            groups = [np.where(labels==p)[0] for p in parents]
            idx = np.concatenate(groups)
            stats.append(dict(h=h,cloud=cloud,**summary(data,e[:,4],np.isin(labels,parents))))
            draws = []
            for _ in range(20):
                sample = np.column_stack([rng.choice(g,(100,len(g))) for g in groups])
                draws.append(np.median(e[sample],axis=1))
            draws = np.vstack(draws)
            for k in range(1,len(names)):
                lo,hi = np.percentile(draws[:,0]-draws[:,k],[2.5,97.5])
                results.append(dict(h=h,cloud=cloud,reference=names[k],n=len(idx),
                    delta=np.median(e[idx,0])-np.median(e[idx,k]),low=lo,high=hi,
                    wins=int((e[idx,0]<e[idx,k]).sum())))
    save_csv(OUT/"paired.csv",results)
    save_csv(OUT/"context_summary.csv",stats)
    save_csv(OUT/"context_scores.csv",detail)


if __name__=="__main__":
    run()
