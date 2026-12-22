"""Descriptive, paired fragment resampling and diagnostic signed rate errors.

Do not interpret these as independent event draws. Mean motion is from later
catalogue elements, not inferred by unwrapping endpoint positions.
"""
import csv
import json
import numpy as np
import torch
from research.cloud_memory_train import OUT,BASE
from research.cloud_memory import initial,moments,inputs
from research.cloud_panel import save_csv


def read(name):
    with (OUT/name).open() as f:
        return list(csv.DictReader(f))


def run():
    rng = np.random.default_rng(20261223)
    rows = read("original_scores.csv")
    params = {r["id"]:r for r in read("original_params.csv")}
    records = {r["id"]:r for r in json.loads((BASE/"original.json").read_text())}
    results = []
    for h in (30,90,180):
        batch = [r for r in rows if int(r["h"])==h]
        rec = [records[r["id"]] for r in batch]
        s,_,anchors = inputs(rec)
        q = initial([r["targets"][str(h)][1] for r in rec])
        z = s.new_tensor([[float(params[r["id"]][k]) for k in ("start","end","tau")] for r in batch])
        d = s.new_tensor([float(r["days"]) for r in batch])
        # A convex relaxation cannot exceed the larger allowed endpoint at
        # any time. This necessary condition does not use learned weights.
        cap = torch.maximum(1.25*anchors[:,0],anchors[:,1:].amax(1))
        required = (q[:,5]/s[:,5]-1)/(3*d)
        rate = (s[:,5]*(1+3*moments(z,d)[0])-q[:,5]).numpy()*1440*180/np.pi
        columns = ["sgp4","static","shared","adaptive","swap_tau"]
        errors = np.array([[float(r[k]) for k in columns] for r in batch])
        labels = np.array([r["cloud"] for r in batch])
        for cloud in ["all","fengyun","both2009","cosmos1408"]:
            parents = sorted(set(labels)) if cloud=="all" else (
                ["iridium","cosmos2251"] if cloud=="both2009" else [cloud])
            groups = [np.where(labels==p)[0] for p in parents]
            idx = np.concatenate(groups)
            draws = []
            for _ in range(20):
                sample = np.column_stack([rng.choice(g,(100,len(g))) for g in groups])
                draws.append(np.median(errors[sample],axis=1))
            draws = np.vstack(draws)
            med = np.median(errors[idx],axis=0)
            for j,k in ((3,0),(2,0),(3,2),(3,4),(3,1)):
                lo,hi = np.percentile(draws[:,j]-draws[:,k],[2.5,97.5])
                results.append(dict(h=h,cloud=cloud,n=len(idx),model=columns[j],
                    above_upper_bound=int((required[idx]>cap[idx]).sum()),
                    below_zero=int((required[idx]<0).sum()),
                    reference=columns[k],delta=med[j]-med[k],low=lo,high=hi,
                    adaptive_rate_bias_deg_day=np.median(rate[idx]),
                    adaptive_abs_rate_deg_day=np.median(abs(rate[idx]))))
    save_csv(OUT/"paired.csv",results)


if __name__=="__main__":
    torch.set_num_threads(1)
    run()
