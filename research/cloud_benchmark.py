"""Run isolated development comparisons. No fitting or changes to deployed models."""
import csv
import json
import numpy as np
import torch
from scipy.stats import wasserstein_distance
from sgp4.api import Satrec

from research.cloud_panel import OUT, WINDOWS, DAY, save_csv
from research.cloud_dynamics import R, prepare, predict

PENALTY = 20000.


def gp(pairs, times):
    out = []
    for pair,t in zip(pairs,times):
        sat = Satrec.twoline2rv(*pair)
        if t is None:
            jd,fr = sat.jdsatepoch,sat.jdsatepochF
        else:
            day,seconds = divmod(t,DAY)
            jd,fr = 2440587.5+day,seconds/DAY
        code,p,v = sat.sgp4(jd,fr)
        out.append([*p,*v,code==0])
    a = np.array(out)
    return a[:,:3],a[:,3:6],a[:,6].astype(bool)


def norm(x):
    return np.linalg.norm(x,axis=1)


def errors(p,v,ok,q,w):
    r = q/norm(q)[:,None]
    n = np.cross(q,w)
    n /= norm(n)[:,None]
    along = np.cross(n,r)
    phase = np.degrees(np.arctan2((p*along).sum(1),(p*r).sum(1)))
    return dict(km=np.where(ok,norm(p-q),PENALTY),failed=~ok,
                phase_deg=phase,radius_km=norm(p)-norm(q),normal_km=((p-q)*n).sum(1),
                velocity_kms=norm(v-w))


def geometry(p,q):
    """Equal weights, simultaneous TEME states. No object pairing in the metrics."""
    def spread(x):
        return np.sqrt(np.mean(norm(x-x.mean(0))**2))
    return dict(centroid_km=np.linalg.norm(p.mean(0)-q.mean(0)),
                rms_spread_delta_km=spread(p)-spread(q),
                altitude_w1_km=wasserstein_distance(norm(p),norm(q)),
                axis_w1_km=np.mean([wasserstein_distance(a,b) for a,b in zip(p.T,q.T)]))


def summary(e,ref,idx):
    x = e["km"][idx]
    good = idx & ~e["failed"]
    metrics = dict(n=len(x),failures=int(e["failed"][idx].sum()),median=np.median(x),
                   mean=x.mean(),capped_mean=np.minimum(x,PENALTY).mean(),
                   p90=np.percentile(x,90),p97=np.percentile(x,97),
                   wins=int((x<ref[idx]).sum()),ties=int((x==ref[idx]).sum()))
    for k in ("phase_deg","normal_km","radius_km","velocity_kms"):
        if good.any():
            metrics[k] = np.median(abs(e[k][good]))
    return metrics


def evaluate(panel):
    records = json.loads((OUT/f"{panel}.json").read_text())
    inputs = prepare(records)
    totals,clouds,rows,checks = [],[],[],[]
    for horizon in WINDOWS:
        ids = np.array([j for j,r in enumerate(records) if str(horizon) in r["targets"]])
        group = [records[j] for j in ids]
        target = [r["targets"][str(horizon)] for r in group]
        times = [r["issue"]+horizon*DAY if panel=="sync" else t[0] for r,t in zip(group,target)]
        dt = np.array([(t-r["times"][-1])/DAY for t,r in zip(times,group)])
        q,w,valid = gp([t[1] for t in target],times if panel=="sync" else [None]*len(group))
        if not valid.all():
            raise ValueError("Invalid catalogue reference",horizon,np.where(~valid))
        sg = gp([r["history"][-1] for r in group],times)
        models = {"sgp4":sg}
        for name,result in predict(inputs,ids,dt):
            p,v,ok = [z.numpy() for z in result]
            models[name] = p,v,ok & np.isfinite(p+v).all(1)
        state = inputs[0][ids].numpy()
        perigee = R*(state[:,6]*(1-state[:,2])-1)
        supported = (perigee>=155)&(perigee<300)&(dt<=7.5)&(dt>=.5)
        labels = np.array([r["cloud"] for r in group])
        all_ok = np.logical_and.reduce([a[2] for a in models.values()])
        base = dict(panel=panel,h=horizon)
        # Keep individual states for independent trajectory and cloud diagnostics.
        np.savez_compressed(OUT/f"{panel}_{horizon}d.npz",
            ids=np.array([r["id"] for r in group]),times=times,reference=np.column_stack((q,w)),
            **{k:np.column_stack(a) for k,a in models.items()})
        data = {k:errors(*a,q,w) for k,a in models.items()}
        ref = data["sgp4"]["km"]
        for j,r in enumerate(group):
            row = dict(**base,id=r["id"],cloud=r["cloud"],origin=r["times"][-1],
                       target=times[j],actual_days=dt[j],perigee=perigee[j],
                       in_domain=int(supported[j]),label_offset_days=(target[j][0]-times[j])/DAY,
                       driver_available=int(float(r["history"][-1][0][20:32])>=2))
            row.update({k:e["km"][j] for k,e in data.items()})
            row.update({k+"_failed":int(e["failed"][j]) for k,e in data.items()})
            rows.append(row)
        for cloud in ["all","both2009",*sorted(set(labels))]:
            idx = (np.ones(len(ids),bool) if cloud=="all" else
                   np.isin(labels,["iridium","cosmos2251"]) if cloud=="both2009" else labels==cloud)
            for name,e in data.items():
                key = dict(**base,cloud=cloud,model=name)
                for scope,mask in [("all",idx),("in_domain",idx&supported)]:
                    if mask.any():
                        totals.append(dict(**key,scope=scope,**summary(e,ref,mask)))
                if panel=="sync" and cloud!="all" and (idx&all_ok).any():
                    mask = idx&all_ok
                    clouds.append(dict(**key,available=idx.sum(),matched=mask.sum(),
                                       **geometry(models[name][0][mask],q[mask])))
        for left,right in [("analytic","sgp4"),("secular","secular_half"),
                           ("midpoint","secular_half"),("transfer","transfer_refined")]:
            a,b = models[left],models[right]
            mask = a[2]&b[2]
            dist = norm(a[0][mask]-b[0][mask])
            checks.append(dict(**base,left=left,right=right,n=mask.sum(),
                               status_diff=(a[2]!=b[2]).sum(),median=np.median(dist),
                               p99=np.percentile(dist,99),maximum=dist.max()))
        print(panel,horizon,len(group),int(supported.sum()),flush=True)
    for suffix,items in [("scores",rows),("summary",totals),("checks",checks),("geometry",clouds)]:
        if items:
            save_csv(OUT/f"{panel}_{suffix}.csv",items)


if __name__ == "__main__":
    torch.set_num_threads(1)
    for panel in ("original","sync"):
        evaluate(panel)
