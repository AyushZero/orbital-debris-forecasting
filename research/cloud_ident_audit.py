"""Matched trajectory, angular, Cartesian and winding diagnostics."""
import csv
import json
import numpy as np
import torch
from research.cloud_phase_audit import collect,read,save_csv,errors,summary,geometry,circular_w1,latitude_arg
from research.cloud_phase_compare import HORIZONS,initial,mean,coefficients,decode
from research.cloud_ident_train import OUT,VARIANTS as TRAINED,FOLDS,WINDOWS,SOURCE
from research.cloud_ident_score import CORRECTIONS
VARIANTS = ("winding","circular",*TRAINED,*CORRECTIONS,"hybrid")
from research.cloud_winding_labels import BASE,TAU

PRIMARY = ("sgp4","adaptive","point","cloud",*VARIANTS)
NEURAL = ("point","cloud",*VARIANTS)


def predictions(panel,h):
    ids,ref,saved = collect(panel,h)
    states = {k:v for k,v in saved.items() if k in PRIMARY or k.startswith(("cloud_seed","point_seed"))}
    for name in VARIANTS:
        seen = np.zeros(len(ids),int)
        for fold in FOLDS:
            folder = SOURCE if name in ("winding","circular") else OUT
            with np.load(folder/f"{panel}_{fold}_{name}_{h}.npz") as run:
                k = run["index"]
                np.add.at(seen,k,1)
                for field in run.files:
                    if field=="index":
                        continue
                    label = name if field=="ensemble" else f"{name}_{field}"
                    if label not in states:
                        states[label] = np.full((len(ids),9),np.nan)
                    states[label][k] = run[field]
        assert np.all(seen==1)
    return ids,ref,states


def compare(panel):
    rng = np.random.default_rng(223)
    rows = {r["id"]:r for r in json.loads((BASE/f"{panel}.json").read_text())}
    truth = {(r["id"],int(r["h"])):r for r in read("cycles.csv") if r["valid"]=="1"}
    totals,shapes,items,checks,paired = [],[],[],[],[]
    histories = {}
    for h in WINDOWS:
        ids,ref,states = predictions(panel,h)
        q,w = ref[:,:3],ref[:,3:]
        labels = np.array([rows[k]["cloud"] for k in ids])
        data = {k:errors(y[:,:3],y[:,3:6],y[:,6].astype(bool),q,w) for k,y in states.items()}
        assert all(np.isfinite(e["km"]).all() for e in data.values())
        common = np.logical_and.reduce([~data[k]["failed"] for k in PRIMARY])
        if h in HORIZONS:
            seeds = np.logical_and.reduce([~e["failed"] for k,e in data.items() if "_seed" in k])
            for name in VARIANTS:
                a,b = states[name],states[name+"_refined"]
                mask = (a[:,6]*b[:,6]).astype(bool)
                delta = np.linalg.norm(a[mask,:3]-b[mask,:3],axis=1)
                checks.append(dict(h=h,model=name,n=mask.sum(),changed=(a[:,6]!=b[:,6]).sum(),
                    median=np.median(delta),p99=np.percentile(delta,99)))
            if panel=="original":
                s = initial([rows[k]["history"][-1] for k in ids])
                d = s.new_tensor([(rows[k]["targets"][str(h)][0]-rows[k]["times"][-1])/86400 for k in ids])
                z = mean(s,d,coefficients(s))
                predicted,_,ok = decode(z)
                match = ok.numpy() & (np.linalg.norm(predicted.numpy()-states["sgp4"][:,:3],axis=1)<.001)
                target = initial([rows[k]["targets"][str(h)][1] for k in ids])
                histories[h] = {}
                for i,k in enumerate(ids):
                    if (k,h) not in truth or not match[i] or not common[i]:
                        continue
                    phi = [float(z[i,3]+z[i,4])]+[states[m][i,8] for m in NEURAL]
                    rate = [float(z[i,5])]+[states[m][i,7] for m in NEURAL]
                    histories[h][k] = ((np.array(phi)-float(truth[k,h]["phase"]))/TAU,
                                       (np.array(rate)-float(target[i,5]))*1440*360/TAU)
        for i,k in enumerate(ids):
            items.append(dict(id=k,parent=labels[i],h=h,**{m:data[m]["km"][i] for m in PRIMARY},
                **{m+"_failed":int(data[m]["failed"][i]) for m in PRIMARY}))
        for cloud in ["all","both2009",*sorted(set(labels))]:
            parents = sorted(set(labels)) if cloud=="all" else (
                ["iridium","cosmos2251"] if cloud=="both2009" else [cloud])
            idx = np.isin(labels,parents)
            for name,e in data.items():
                key = dict(h=h,cloud=cloud,model=name)
                good = idx&~e["failed"]
                theta = np.deg2rad(e["phase_deg"][good])
                totals.append(dict(**key,**summary(e,data["sgp4"]["km"],idx),
                    over90=np.mean(abs(theta)>np.pi/2),variance=1-abs(np.exp(1j*theta).mean())))
                if panel!="sync" or cloud=="all" or name.endswith("_refined"):
                    continue
                m = idx & (common if name in PRIMARY else seeds)
                p,v = states[name][m,:3],states[name][m,3:6]
                shapes.append(dict(**key,available=idx.sum(),matched=m.sum(),**geometry(p,q[m]),
                    angular_w1_deg=circular_w1(latitude_arg(p,v),latitude_arg(q[m],w[m]))))
            if h in HORIZONS and cloud in ("all","cosmos1408","both2009","fengyun"):
                groups = [np.where(labels==p)[0] for p in parents]
                a = np.stack([data[k]["km"] for k in PRIMARY],1)
                draws = []
                for _ in range(20):
                    sample = np.column_stack([rng.choice(g,(100,len(g))) for g in groups])
                    draws.append(np.median(a[sample],axis=1))
                draws = np.vstack(draws)
                for name in VARIANTS[1:]:
                    i = PRIMARY.index(name)
                    for control in ("sgp4","cloud","winding","individual","harmonic","circular","history"):
                        if control==name:
                            continue
                        j = PRIMARY.index(control)
                        lo,hi = np.percentile(draws[:,i]-draws[:,j],[2.5,97.5])
                        paired.append(dict(h=h,cloud=cloud,model=name,control=control,n=idx.sum(),
                            delta=np.median(a[idx,i])-np.median(a[idx,j]),low=lo,high=hi,
                            wins=(a[idx,i]<a[idx,j]).sum()))
    for name,table in [("scores",items),("summary",totals),("geometry",shapes),("checks",checks),("paired",paired)]:
        if table:
            save_csv(OUT/f"{panel}_{name}.csv",table)
    if histories:
        keys = sorted(set.intersection(*(set(v) for v in histories.values())))
        cycles = []
        for cloud in ["all","fengyun","iridium","cosmos2251","cosmos1408"]:
            for cut in ("standard","strict"):
                pick = [k for k in keys if (cloud=="all" or rows[k]["cloud"]==cloud) and
                        (cut=="standard" or all(truth[k,h]["strict"]=="1" for h in HORIZONS))]
                if not pick:
                    continue
                for h in HORIZONS:
                    a = np.array([histories[h][k] for k in pick])
                    for i,name in enumerate(("analytic",*NEURAL)):
                        turns,rate = a[:,:,i].T
                        cycles.append(dict(h=h,cloud=cloud,cut=cut,model=name,n=len(pick),
                            signed_turns=np.median(turns),median_abs_turns=np.median(abs(turns)),
                            p90_abs_turns=np.percentile(abs(turns),90),whole_turn=np.mean(abs(turns)>=1),
                            median_abs_rate_deg_day=np.median(abs(rate))))
        save_csv(OUT/"longitudinal.csv",cycles)


if __name__=="__main__":
    torch.set_num_threads(1)
    for panel in ("original","sync"):
        compare(panel)
