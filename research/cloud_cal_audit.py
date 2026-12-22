"""Paired deterministic and predictive comparisons, one event held out."""
import json
import numpy as np
from research.cloud_cal_score import OUT,OLD,BASE,H,FOLDS,DRAWS,save_csv
from research.cloud_phase_audit import geometry,latitude_arg,circular_w1,summary,errors,PREVIOUS
from research.cloud_benchmark import PENALTY
from research.native_elements import initial

CORE = ("sgp4","fixed","adaptive","point","individual","hybrid","blend","anchored","calibrated")


def load(panel,h):
    path = f"{panel}_{h}d.npz"
    with np.load(BASE/path) as a,np.load(PREVIOUS/path) as b:
        ids,q = a["ids"],a["reference"]
        assert np.array_equal(ids,b["ids"])
        states = {k:b[k] for k in ("sgp4","fixed","adaptive")}
    new = {k:np.full((len(ids),8),np.nan) for k in CORE[3:]+("refined",)}
    draws = np.full((DRAWS,len(ids),8),np.nan)
    seeds = np.full((5,len(ids),8),np.nan)
    seen = np.zeros(len(ids),int)
    for fold in FOLDS:
        with np.load(OUT/f"{panel}_{fold}_{h}.npz") as a:
            k = a["index"]
            np.add.at(seen,k,1)
            for name in ("blend","anchored","calibrated","refined"):
                new[name][k] = a[name]
            draws[:,k] = a["draws"]
        for name in ("point","individual","hybrid"):
            folder = OLD if name!="point" else OUT.parent/"cloud-phase-v1"
            with np.load(folder/f"{panel}_{fold}_{name}_{h}.npz") as b:
                assert np.array_equal(k,b["index"])
                new[name][k] = b["ensemble"][:,:8]
                if name=="hybrid":
                    for i in range(5):
                        seeds[i,k] = b[f"seed{i}"][:,:8]
    assert (seen==1).all() and np.isfinite(draws[:,:,6]).all()
    states.update(new)
    return ids,q,states,draws,seeds


def shape(y,q):
    return dict(**geometry(y[:,:3],q[:,:3]),
        angular_w1_deg=circular_w1(latitude_arg(y[:,:3],y[:,3:6]),latitude_arg(q[:,:3],q[:,3:6])))


def energy(draws,q):
    # All invalid draws occupy one exit state; distance to any live state
    # is the same 20,000 km benchmark penalty. Empirical energy score.
    p = draws[:,:,:3]
    valid = draws[:,:,6].astype(bool)
    cost = np.where(valid,np.linalg.norm(p-q[None,:,:3],axis=2),PENALTY).mean(0)
    for i in range(1,len(draws)):
        dist = np.linalg.norm(p[i]-p[:i],axis=2)
        cost -= np.where(valid[i]&valid[:i],dist,PENALTY*(valid[i]!=valid[:i])).sum(0)/len(draws)**2
    return cost


def interval(draws,truth):
    lo,hi = np.quantile(draws,[.1,.9],axis=0)
    return (lo<=truth)&(truth<=hi),hi-lo


def run():
    rng = np.random.default_rng(811)
    points,clouds,coverage,pairs,checks,objects,cloud_ranges = [],[],[],[],[],[],[]
    for panel in ("original","sync"):
        rows = {r["id"]:r for r in json.loads((BASE/f"{panel}.json").read_text())}
        for h in H:
            ids,q,states,draws,seeds = load(panel,h)
            labels = np.array([rows[k]["cloud"] for k in ids])
            ref = initial([rows[k]["targets"][str(h)][1] for k in ids])[:,5].numpy() if panel=="original" else None
            data = {k:errors(y[:,:3],y[:,3:6],y[:,6].astype(bool),q[:,:3],q[:,3:6])
                    for k,y in states.items()}
            valid = np.logical_and.reduce([~data[k]["failed"] for k in CORE])
            a,b = states["calibrated"],states["refined"]
            sel = (a[:,6]*b[:,6]).astype(bool)
            checks.append(dict(panel=panel,h=h,changed=(a[:,6]!=b[:,6]).sum(),
                median=np.median(np.linalg.norm(a[sel,:3]-b[sel,:3],axis=1))))
            live = draws[:,:,6].astype(bool)
            for i,k in enumerate(ids):
                objects.append(dict(panel=panel,h=h,id=k,cloud=labels[i],exit_fraction=1-live[:,i].mean(),
                    **{name:data[name]["km"][i] for name in CORE}))
            prob = {}
            stable = valid & live.all(0) & seeds[:,:,6].astype(bool).all(0)
            for name,y in [("hybrid",seeds),("calibrated",draws)]:
                center = states[name][:,:3]
                radii = np.linalg.norm(y[:,:,:3]-center[None],axis=2)
                radius = np.quantile(radii,.8,axis=0)
                hit = np.linalg.norm(center-q[:,:3],axis=1)<=radius
                prob[name] = dict(energy=energy(y,q),radius=radius,hit=hit,failed=1-y[:,:,6].mean(0))
                if ref is not None:
                    ok,width = interval(y[:,:,7],ref)
                    prob[name].update(rate_hit=ok,rate_width=width*1440*360/(2*np.pi))
            for cloud in ["all",*sorted(set(labels))]:
                idx = np.ones(len(ids),bool) if cloud=="all" else labels==cloud
                key = dict(panel=panel,h=h,cloud=cloud)
                for name in CORE:
                    points.append(dict(**key,model=name,**summary(data[name],data["sgp4"]["km"],idx)))
                good = idx & stable
                for name,p in prob.items():
                    coverage.append(dict(**key,model=name,n=idx.sum(),stable=good.sum(),
                        energy=p["energy"][idx].mean(),exit_fraction=p["failed"][idx].mean(),
                        position80=p["hit"][good].mean(),radius80=np.median(p["radius"][good]),
                        rate80=p["rate_hit"][good].mean() if ref is not None else "",
                        width_deg_day=np.median(p["rate_width"][good]) if ref is not None else ""))
                if cloud=="all":
                    groups = [np.flatnonzero(labels==c) for c in sorted(set(labels))]
                    for left,right in [("calibrated","fixed"),("calibrated","blend"),("calibrated","sgp4"),
                                       ("blend","hybrid"),("blend","sgp4")]:
                        u,v = data[left]["km"],data[right]["km"]
                        delta = []
                        for _ in range(10):
                            sample = np.column_stack([rng.choice(g,(100,len(g))) for g in groups])
                            delta.extend(np.median(u[sample],1)-np.median(v[sample],1))
                        lo,hi = np.percentile(delta,[2.5,97.5])
                        pairs.append(dict(**key,model=left,control=right,delta=np.median(u)-np.median(v),lo=lo,hi=hi))
                    continue
                if panel!="sync":
                    continue
                for group,mask in [("common",valid&idx),("stable",good)]:
                    for name in CORE:
                        clouds.append(dict(**key,model=name,group=group,n=idx.sum(),matched=mask.sum(),
                                           **shape(states[name][mask],q[mask])))
                for name,y in [("hybrid",seeds),("calibrated",draws)]:
                    z = y[:,good,:]
                    pooled = z.reshape(-1,8)
                    clouds.append(dict(**key,model=name+"_mixture",group="stable",n=idx.sum(),matched=good.sum(),
                                       **shape(pooled,np.tile(q[good],(len(y),1)))))
                    truth = q[good,:3]
                    inside,width = interval(z[:,:,:3].mean(1),truth.mean(0))
                    hit,span = interval(np.linalg.norm(z[:,:,:3],axis=2).mean(1),np.linalg.norm(truth,axis=1).mean())
                    cloud_ranges.append(dict(**key,model=name,n=good.sum(),axes80=inside.sum(),
                        avg_width_km=width.mean(),mean_radius80=int(hit),span_km=span))
    for name,table in [("trajectory",points),("geometry",clouds),("coverage",coverage),("paired",pairs),
                       ("checks",checks),("objects",objects),("cloud_intervals",cloud_ranges)]:
        save_csv(OUT/f"{name}.csv",table)


if __name__=="__main__":
    run()
