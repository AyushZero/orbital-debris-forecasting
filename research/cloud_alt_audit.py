"""Matched point, cloud, and uncertainty diagnostics. No held-event scale tuning."""
import csv,json
import numpy as np
from research.cloud_alt_profile import OUT,PREV
from research.cloud_cal_audit import load,H,BASE,shape,summary,errors,energy,interval,save_csv
from research.cloud_cal_score import FOLDS,event
from research.native_elements import initial

MODELS = ("sgp4","fixed","adaptive","hybrid","blend","calibrated","frozen_ratio","profile")


def transfer(score,err,group):
    # Use only analytical SGP4 residuals of other families. Using archived
    # cross-fit neural residuals here could indirectly expose the test family.
    result = np.zeros_like(err,dtype=float)
    for fold in np.unique(group):
        train = np.flatnonzero(group!=fold)
        assert len(train)>0
        train = train[np.argsort(score[train])]
        test = np.flatnonzero(group==fold)
        size = min(len(train),int(np.ceil(2*np.sqrt(len(train)))))
        i = np.searchsorted(score[train],score[test])
        k = (i-size//2).clip(0,len(train)-size)
        block = train[k[:,None]+np.arange(size)]
        result[test] = np.quantile(err[block],.8,axis=1,method="higher")
    return result


def reliability(err,radius):
    return dict(coverage=np.mean(err<=radius),median_km=np.median(radius),
                quantile_loss=np.maximum(.8*(err-radius),.2*(radius-err)).mean())


def bootstrap(labels,u,v):
    rng = np.random.default_rng(67)
    groups = [np.where(labels==k)[0] for k in np.unique(labels)]
    delta = []
    for _ in range(10):
        idx = np.column_stack([rng.choice(g,(100,len(g))) for g in groups])
        delta.extend(np.median(u[idx],1)-np.median(v[idx],1))
    return np.percentile(delta,[2.5,97.5])


def run():
    points,clouds,uncertainty,changes,detail,cloud_ci = [],[],[],[],[],[]
    for panel in ("original","sync"):
        rows = {r["id"]:r for r in json.loads((BASE/f"{panel}.json").read_text())}
        controls = {}
        for fold in FOLDS:
            with (OUT/f"{panel}_{fold}_controls.csv").open() as f:
                controls.update({r["id"]:r for r in csv.DictReader(f)})
        for h in H:
            ids,q,states,scalar,_ = load(panel,h)
            draws = np.zeros_like(scalar)
            for name in ("profile","frozen_ratio","refined"):
                states[name] = np.zeros_like(states["calibrated"])
            seen = np.zeros(len(ids),int)
            for fold in FOLDS:
                with np.load(OUT/f"{panel}_{fold}_{h}.npz") as data:
                    ix = data["index"]
                    np.add.at(seen,ix,1)
                    draws[:,ix] = data["draws"]
                    for name in ("profile","frozen_ratio","refined"):
                        states[name][ix] = data[name]
            assert (seen==1).all()
            labels = np.array([rows[k]["cloud"] for k in ids])
            families = np.array([event(k) for k in labels])
            data = {k:errors(y[:,:3],y[:,3:6],y[:,6].astype(bool),q[:,:3],q[:,3:6])
                    for k,y in states.items() if k in MODELS}
            matched = np.logical_and.reduce([~v["failed"] for v in data.values()])
            stable = matched & draws[:,:,6].astype(bool).all(0) & scalar[:,:,6].astype(bool).all(0)
            weight = np.array([float(controls[k]["weight"]) for k in ids])
            proxy = transfer(weight,data["sgp4"]["km"],families)
            position = {}
            for name,d in (("calibrated",scalar),("profile",draws)):
                raw = np.quantile(np.linalg.norm(d[:,:,:3]-states[name][None,:,:3],axis=2),.8,axis=0)
                position[name] = raw,energy(d,q)
            ref = initial([rows[k]["targets"][str(h)][1] for k in ids])[:,5].numpy() if panel=="original" else None
            for i,k in enumerate(ids):
                detail.append(dict(panel=panel,h=h,id=k,cloud=labels[i],valid=int(stable[i]),
                    perigee=controls[k]["perigee"],lower=controls[k]["lower"],upper=controls[k]["upper"],
                    transfer_km=proxy[i],profile_radius=position["profile"][0][i],
                    exits=int((draws[:,i,6]==0).sum()),**{m:data[m]["km"][i] for m in MODELS}))
            for cloud in ("all",*sorted(set(labels))):
                idx = labels==cloud if cloud!="all" else np.ones(len(q),bool)
                sel = stable&idx
                key = dict(panel=panel,h=h,cloud=cloud)
                for m in MODELS:
                    points.append(dict(**key,model=m,**summary(data[m],data["sgp4"]["km"],idx)))
                for name,d in (("calibrated",scalar),("profile",draws)):
                    raw,e = position[name]
                    for kind,radius in (("raw",raw),("transfer",proxy)):
                        uncertainty.append(dict(**key,model=name,kind=kind,n=idx.sum(),matched=sel.sum(),
                            energy=e[idx].mean(),invalid_draws=int((d[:,idx,6]==0).sum()),
                            motion80=interval(d[:,sel,7],ref[sel])[0].mean() if ref is not None else "",
                            **reliability(data[name]["km"][sel],radius[sel])))
                if cloud=="all":
                    for other in ("sgp4","calibrated","fixed"):
                        a,b = data["profile"]["km"],data[other]["km"]
                        lo,hi = bootstrap(labels,a,b)
                        changes.append(dict(**key,control=other,delta=np.median(a)-np.median(b),low=lo,high=hi,
                            validity_changes=int((states["profile"][:,6]!=states["refined"][:,6]).sum())))
                    continue
                if panel!="sync":
                    continue
                for m in MODELS:
                    clouds.append(dict(**key,model=m,n=idx.sum(),matched=sel.sum(),**shape(states[m][sel],q[sel])))
                for name,d in (("calibrated",scalar),("profile",draws)):
                    y = d[:,sel]
                    clouds.append(dict(**key,model=name+"_mix",n=idx.sum(),matched=sel.sum(),
                        **shape(y.reshape(-1,8),np.tile(q[sel],(len(y),1)))))
                    ok,width = interval(y[:,:,:3].mean(1),q[sel,:3].mean(0))
                    hit,span = interval(np.linalg.norm(y[:,:,:3],axis=2).mean(1),np.linalg.norm(q[sel,:3],axis=1).mean())
                    cloud_ci.append(dict(**key,model=name,axes80=ok.sum(),width=width.mean(),radius80=int(hit),span=span))
    for name,table in (("trajectory",points),("geometry",clouds),("coverage",uncertainty),
                       ("paired",changes),("detail",detail),("cloud_ci",cloud_ci)):
        save_csv(OUT/f"{name}.csv",table)


if __name__=="__main__":
    run()
