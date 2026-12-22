"""Matched longitudinal phase and paired development comparisons."""
import json
import numpy as np
import torch
from research.cloud_phase_audit import collect,read,save_csv,MODES,BASE,OUT
from research.native_elements import initial,coefficients,mean,decode

HORIZONS = (30,90,180)


def longitudinal():
    rows = {r["id"]:r for r in json.loads((BASE/"original.json").read_text())}
    truth = {(r["id"],int(r["h"])):r for r in read("cycles.csv") if r["valid"]=="1"}
    values = {}
    for h in HORIZONS:
        ids,_,states = collect("original",h)
        with np.load(BASE/f"original_{h}d.npz") as old:
            d = (old["times"]-np.array([rows[k]["times"][-1] for k in ids]))/86400
        s = initial([rows[k]["history"][-1] for k in ids])
        z = mean(s,s.new_tensor(d),coefficients(s))
        p,_,ok = decode(z)
        # Check the independent near-Earth formula against external SGP4 first.
        match = ok.numpy() & (states["sgp4"][:,6]>0) & (
            np.linalg.norm(p.numpy()-states["sgp4"][:,:3],axis=1)<.001)
        values[h] = {}
        for i,k in enumerate(ids):
            if (k,h) not in truth or not match[i] or not all(states[m][i,6] for m in MODES):
                continue
            phi = [float(z[i,3]+z[i,4])]+[states[m][i,8] for m in MODES]
            values[h][k] = (np.array(phi)-float(truth[k,h]["phase"]))/(2*np.pi)
    keys = sorted(set.intersection(*(set(v) for v in values.values())))
    output = []
    for cloud in ["all","fengyun","iridium","cosmos2251","cosmos1408"]:
        for cut in ["standard","strict"]:
            pick = [k for k in keys if (cloud=="all" or rows[k]["cloud"]==cloud) and
                    (cut=="standard" or all(truth[k,h]["strict"]=="1" for h in HORIZONS))]
            if not pick:
                continue
            for h in HORIZONS:
                a = np.stack([values[h][k] for k in pick])
                for name,v in zip(["analytic",*MODES],a.T):
                    output.append(dict(cloud=cloud,cut=cut,n=len(pick),h=h,model=name,
                        signed_turns=np.median(v),median_abs_turns=np.median(abs(v)),
                        p90_abs_turns=np.percentile(abs(v),90),whole_turn=np.mean(abs(v)>=1)))
    save_csv(OUT/"longitudinal.csv",output)


def paired():
    rng = np.random.default_rng(170)
    results = []
    for panel in ("original","sync"):
        rows = read(panel+"_scores.csv")
        for h in HORIZONS:
            a = [r for r in rows if int(r["h"])==h]
            parents = np.array([r["parent"] for r in a])
            groups = [np.where(parents==k)[0] for k in sorted(set(parents))]
            names = ["sgp4",*MODES,"both_five","both_empty"]
            if panel=="sync":
                names.append("both_shuffled")
            errors = np.array([[float(r[k]) for k in names] for r in a])
            draws = []
            for _ in range(20):
                sample = np.column_stack([rng.choice(k,(100,len(k))) for k in groups])
                draws.append(np.median(errors[sample],axis=1))
            draws = np.vstack(draws)
            for m,c in [("cloud","point"),("peer","point"),("both","cloud"),("both","peer"),
                        *[(k,"sgp4") for k in MODES],*[("both",k) for k in names[5:]]]:
                i,j = names.index(m),names.index(c)
                lo,hi = np.percentile(draws[:,i]-draws[:,j],[2.5,97.5])
                results.append(dict(panel=panel,h=h,model=m,control=c,n=len(a),
                    wins=int((errors[:,i]<errors[:,j]).sum()),delta=np.median(errors[:,i])-np.median(errors[:,j]),
                    low=lo,high=hi))
    save_csv(OUT/"paired.csv",results)


if __name__=="__main__":
    torch.set_num_threads(1)
    longitudinal()
    paired()
