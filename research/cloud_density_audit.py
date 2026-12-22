"""Paired development diagnostics. Resample within parent, not across events."""
import csv
import numpy as np
from research.cloud_atmosphere import OUT
from research.cloud_panel import save_csv


def run():
    folder = OUT/"refined"
    with (folder/"original_scores.csv").open() as f:
        rows = list(csv.DictReader(f))
    with open("results/pilot/cosmos1408/seed0/fixed/pilot-persistence.csv") as f:
        pilot = {r["id"]:float(r["actual_days"]) for r in csv.DictReader(f)
                 if r["horizon_days"]=="30" and r["status"]=="ok"}
    old = [r for r in rows if r["h"]=="30" and r["id"] in pilot]
    assert len(old)==len(pilot) and all(abs(float(r["days"])-pilot[r["id"]])<1e-9 for r in old)
    save_csv(folder/"pilot.csv",old)
    rng = np.random.default_rng(310)
    comparisons,diagnostics = [],[]
    for h in ("30","90","180"):
        panel = [r for r in rows if r["h"]==h]
        labels = np.array([r["cloud"] for r in panel])
        names = ["learned","memory","constant","sgp4"]
        values = np.array([[float(r[k]) for k in names] for r in panel])
        valid = np.array([[r[k+"_failed"]=="0" for k in names] for r in panel])
        for cloud in ("all","fengyun","both2009","cosmos1408"):
            parents = sorted(set(labels)) if cloud=="all" else (
                ["iridium","cosmos2251"] if cloud=="both2009" else [cloud])
            groups = [np.where(labels==k)[0] for k in parents]
            ids = np.concatenate(groups)
            draws = []
            for _ in range(20):
                sample = np.column_stack([rng.choice(g,(100,len(g))) for g in groups])
                draws.append(np.median(values[sample],axis=1))
            draws = np.vstack(draws)
            for k in range(1,len(names)):
                lo,hi = np.percentile(draws[:,0]-draws[:,k],[2.5,97.5])
                good = ids[valid[ids,0]&valid[ids,k]]
                comparisons.append(dict(h=h,cloud=cloud,control=names[k],n=len(ids),
                    delta=np.median(values[ids,0])-np.median(values[ids,k]),low=lo,high=hi,
                    complete=len(good),complete_delta=np.median(values[good,0])-np.median(values[good,k]),
                    wins=int((values[ids,0]<values[ids,k]).sum())))
        candidates = [r for r in panel if r["cloud"]=="cosmos1408"]
        variants = ["frozen","instant","memory","observed","constant","learned","learned_observed"]
        paired = [r for r in candidates if all(r[k+"_rate"] for k in variants)]
        for k in variants:
            rate = np.array([float(r[k+"_rate"]) for r in paired])
            diagnostics.append(dict(h=h,model=k,available=len(candidates),common=len(paired),
                negative=int((rate<0).sum()),bias=np.median(rate),median_abs=np.median(abs(rate)),
                median_km=np.median([float(r[k]) for r in paired])))
    save_csv(folder/"paired.csv",comparisons)
    save_csv(folder/"cosmos_rates.csv",diagnostics)


if __name__=="__main__":
    run()
