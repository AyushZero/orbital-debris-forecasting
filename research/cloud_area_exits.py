"""Audit the day-180 synchronized Cosmos-1408 failure mode without refitting."""
import json
import torch
import numpy as np
from research.cloud_area import BASE,OUT,initial
from research.cloud_area_audit import read
from research.cloud_density import Atmosphere,forecast
from research.cloud_panel import save_csv


def run():
    torch.set_num_threads(1)
    env = Atmosphere()
    records = {r["id"]:r for r in json.loads((BASE/"sync.json").read_text())}
    areas = {r["id"]:r for r in read("sync_area.csv")}
    rows = [r for r in read("sync_scores.csv") if r["h"]=="180" and r["cloud"]=="cosmos1408"]
    group = [records[r["id"]] for r in rows]
    s = initial([r["history"][-1] for r in group])
    d = s.new_tensor([float(r["days"]) for r in rows])
    j,frac = env.index(group)
    x = s.new_tensor([float(areas[r["id"]]["encoder"]) for r in rows])
    fine = forecast(s,d,env,(j,frac),area=x,steps=4*181)
    with np.load(OUT/"sync_180d.npz") as archive:
        k = {key:i for i,key in enumerate(archive["ids"])}
        coarse = archive["encoder"][[k[r["id"]] for r in rows]]
    # Compare exit decisions and residuals on paired successes.
    ok = fine[:,6].astype(bool)&coarse[:,6].astype(bool)
    print(len(group),int((fine[:,6]==0).sum()),int((fine[:,6]!=coarse[:,6]).sum()),
          np.percentile(np.linalg.norm(fine[ok,:3]-coarse[ok,:3],axis=1),[50,99]))
    result = []
    for failed in (0,1):
        ids = np.where(coarse[:,6]==1-failed)[0]
        direct = np.array([float(areas[rows[i]["id"]]["direct"]) for i in ids])
        vals = x.numpy()[ids]
        result.append(dict(failed=failed,n=len(ids),fine_failed=(fine[ids,6]==0).sum(),
            median_direct=np.median(direct),median_encoder=np.median(vals),
            median_ratio=np.median(vals/direct),direct_failed=sum(int(rows[i]["direct_failed"]) for i in ids),
            median_perigee=np.median((6378.135*(s[ids,6]*(1-s[ids,2])-1)).numpy())))
    save_csv(OUT/"exit_audit.csv",result)


if __name__=="__main__":
    run()
