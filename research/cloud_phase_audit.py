"""Individual phase drift, cloud geometry and circular distribution distances."""
import csv
import numpy as np
from research.cloud_phase import OUT,BASE,PREVIOUS,FOLDS,MODES
from research.cloud_benchmark import errors,summary,geometry,save_csv,norm
from research.cloud_panel import WINDOWS

PRIMARY = ("sgp4","adaptive",*MODES)


def read(name):
    with (OUT/name).open() as f:
        return list(csv.DictReader(f))


def latitude_arg(p,v):
    """True argument of latitude about each non-equatorial orbit's ascending node."""
    normal = np.cross(p,v)
    normal /= norm(normal)[:,None]
    node = np.cross([0.,0.,1.],normal)
    return np.arctan2((p*np.cross(normal,node)).sum(1),(p*node).sum(1))


def circular_w1(x,y):
    """Equal-mass empirical Wasserstein-1 on a circle, in degrees."""
    z = np.r_[x,y]%(2*np.pi)
    order = np.argsort(z)
    gaps = np.diff(np.r_[z[order],z[order[0]]+2*np.pi])
    cdf = np.where(order<len(x),1.,-1.).cumsum()/len(x)
    rank = np.argsort(cdf)
    median = cdf[rank[np.searchsorted(np.cumsum(gaps[rank]),np.pi)]]
    return np.degrees(gaps@abs(cdf-median))


def collect(panel,h):
    filename = f"{panel}_{h}d.npz"
    with np.load(BASE/filename) as base,np.load(PREVIOUS/filename) as old:
        ids = base["ids"]
        reference = base["reference"]
        assert np.array_equal(ids,old["ids"])
        states = {k:old[k] for k in ("sgp4","adaptive")}
    for mode in MODES:
        seen = np.zeros(len(ids),int)
        for fold in FOLDS:
            with np.load(OUT/f"{panel}_{fold}_{mode}_{h}.npz") as batch:
                b = batch["index"]
                np.add.at(seen,b,1)
                for k in batch.files:
                    if k=="index":
                        continue
                    name = mode if k=="ensemble" else f"{mode}_{k}"
                    if name not in states:
                        states[name] = np.full((len(ids),9),np.nan)
                    states[name][b] = batch[k]
        assert np.all(seen==1)
    return ids,reference,states


def audit(panel):
    supports = {r["id"]:r for f in FOLDS for r in read(f"{panel}_{f}_support.csv")}
    resolved = {(r["id"],int(r["h"])):float(r["phase"]) for r in read("cycles.csv") if r["valid"]=="1"}
    totals,clouds,cycles,points = [],[],[],[]
    for h in WINDOWS:
        ids,ref,states = collect(panel,h)
        q,w = ref[:,:3],ref[:,3:]
        labels = np.array([supports[k]["cloud"] for k in ids])
        data = {k:errors(v[:,:3],v[:,3:6],v[:,6].astype(bool),q,w) for k,v in states.items()}
        assert all(np.isfinite(e["km"]).all() for e in data.values())
        common = np.logical_and.reduce([~data[k]["failed"] for k in PRIMARY])
        seed_common = np.logical_and.reduce([~v["failed"] for k,v in data.items() if "_seed" in k]) if h>=30 else common
        truth = np.array([resolved.get((k,h),np.nan) for k in ids])
        for i,key in enumerate(ids):
            points.append(dict(h=h,id=key,parent=labels[i],peers=supports[key]["count"],
                **{k:e["km"][i] for k,e in data.items() if "_seed" not in k},
                **{k+"_failed":int(e["failed"][i]) for k,e in data.items() if "_seed" not in k}))
        for cloud in ["all","both2009",*sorted(set(labels))]:
            idx = (np.ones(len(ids),bool) if cloud=="all" else
                   np.isin(labels,["iridium","cosmos2251"]) if cloud=="both2009" else labels==cloud)
            for name,e in data.items():
                key = dict(h=h,cloud=cloud,model=name)
                good = idx&~e["failed"]
                theta = np.deg2rad(e["phase_deg"][good])
                resultant = np.exp(1j*theta).mean()
                totals.append(dict(**key,**summary(e,data["sgp4"]["km"],idx),
                    over90=np.mean(abs(theta)>np.pi/2),circular_variance=1-abs(resultant),
                    circular_bias_deg=np.degrees(np.angle(resultant))))
                if panel=="original" and h>=30 and name in MODES:
                    m = idx&common&np.isfinite(truth)
                    turns = (states[name][m,8]-truth[m])/(2*np.pi)
                    cycles.append(dict(**key,available=int(idx.sum()),resolved=int((idx&np.isfinite(truth)).sum()),
                        matched=int(m.sum()),median_abs_turns=np.median(abs(turns)),p90_abs_turns=np.percentile(abs(turns),90),
                        half_turn=np.mean(abs(turns)>=.5),whole_turn=np.mean(abs(turns)>=1)))
                if panel!="sync" or cloud=="all":
                    continue
                if name in PRIMARY:
                    m = idx&common
                elif "_seed" in name:
                    m = idx&seed_common
                else:
                    continue
                p,v = states[name][m,:3],states[name][m,3:6]
                phi = latitude_arg(p,v)
                target = latitude_arg(q[m],w[m])
                clouds.append(dict(**key,available=idx.sum(),matched=m.sum(),**geometry(p,q[m]),
                    angular_w1_deg=circular_w1(phi,target),
                    concentration_error=abs(abs(np.exp(1j*phi).mean())-abs(np.exp(1j*target).mean()))))
    for label,items in [("summary",totals),("geometry",clouds),("cycles",cycles),("scores",points)]:
        if items:
            save_csv(OUT/f"{panel}_{label}.csv",items)


if __name__=="__main__":
    for panel in ("original","sync"):
        audit(panel)
