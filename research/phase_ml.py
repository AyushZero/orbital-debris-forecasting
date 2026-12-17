"""Frozen event holdouts. Use only prefix features and rotate in predicted orbital plane."""
from pathlib import Path
import csv
import joblib
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits
from debris.prepare import atomic
from debris.report import read
from debris.run import FOLDS, fingerprint
from research.sgp4_states import ROOT, HORIZONS
from research.catalogue_reference import save_csv

BASIC="altitude ecc inclination flux ap kp bstar".split()
FULL=BASIC+"median_b mad_b drift_b count span".split()
OUT=ROOT/"phase"
EVENTS=("fengyun","both2009","cosmos1408")
CAP=.10


def unit(x):
    n=np.linalg.norm(x,axis=1,keepdims=True)
    if np.any(n==0) or not np.isfinite(n).all():
        raise ValueError("Invalid orbital basis")
    return x/n


def basis(state):
    r=state[:,:3]
    normal=unit(np.cross(r,state[:,3:]))
    return r,np.cross(normal,r)


def angle(state,truth):
    r,t=basis(state)
    return np.arctan2((truth*t).sum(1),(truth*r).sum(1))


def rotate(state,delta):
    r,t=basis(state)
    d=np.clip(delta,-CAP,CAP)[:,None]
    return np.cos(d)*r+np.sin(d)*t


def matrix(rows,keys):
    data=np.array([[float(r[k]) for k in keys] for r in rows])
    if not np.isfinite(data).all():
        raise ValueError("Nonfinite inputs")
    return data


def experiment(rows,fold,h,folder):
    train=[r for r in rows if r["cloud"] not in FOLDS[fold]]
    test=[r for r in rows if r["cloud"] in FOLDS[fold]]
    assert not {r["id"] for r in train}&{r["id"] for r in test}
    def state(sample,name):
        return matrix(sample,[name+"_"+c for c in "xyzuvw"])
    def truth(sample):
        return matrix(sample,["truth_"+c for c in "xyz"])
    predicted={k:state(test,k)[:,:3] for k in ("base","smooth")}
    output=[{k:r[k] for k in ("id","cloud","epoch","origin","smooth_code","window_cut")} for r in test]
    for name,ref,cols in (("basic","base",BASIC),("history","base",FULL),("combined","smooth",FULL)):
        target=angle(state(train,ref),truth(train))
        model=HistGradientBoostingRegressor(loss="absolute_error",max_iter=80,learning_rate=.05,
            max_leaf_nodes=7,min_samples_leaf=40,l2_regularization=1.,early_stopping=False,random_state=42)
        model.fit(matrix(train,cols),np.clip(target,-CAP,CAP))
        d=model.predict(matrix(test,cols))
        predicted[name]=rotate(state(test,ref),d)
        for row,value in zip(output,d):
            row[name+"_rad"]=float(np.clip(value,-CAP,CAP))
        joblib.dump(dict(model=model,features=cols,ref=ref,cap=CAP),folder/(name+".joblib"))
    errors={k:np.linalg.norm(p-truth(test),axis=1) for k,p in predicted.items()}
    base=errors["base"]
    np.testing.assert_allclose(base,matrix(test,["error_km"]).ravel(),rtol=2e-15,atol=1e-6)
    report=[]
    for k,e in errors.items():
        assert np.isfinite(e).all()
        for row,value in zip(output,e):
            row[k+"_km"]=value
        report.append(dict(days=h,event=fold,model=k,train=len(train),scored=len(e),
          smooth_fallback=sum(int(r["smooth_code"])!=0 for r in test),
          median_km=np.median(e),p90_km=np.quantile(e,.9),paired_delta_km=np.median(e-base),
          wins=int(sum(e<base)),ties=int(sum(e==base)),worse_over_100km=int(sum(e-base>100))))
    save_csv(folder/"predictions.csv",output)
    atomic(folder/"complete.json",report)
    return report


def main():
    OUT.mkdir(exist_ok=True)
    config=dict(hash=fingerprint([Path(__file__),Path("research/sgp4_states.py"),Path("debris/run.py"),
                       *[ROOT/f"states-{h}.csv" for h in HORIZONS]]))
    stamp=OUT/"manifest.json"
    if stamp.exists() and read(stamp)!=config:
        raise ValueError("Use a new destination for changed experiment")
    atomic(stamp,config)
    reports=[]
    with threadpool_limits(limits=1):
        for h in HORIZONS:
            with (ROOT/f"states-{h}.csv").open() as f:
                rows=list(csv.DictReader(f))
            for fold in EVENTS:
                folder=OUT/f"{h}d-{fold}"
                folder.mkdir(exist_ok=True)
                done=folder/"complete.json"
                reports.extend(read(done) if done.exists() else experiment(rows,fold,h,folder))
                save_csv(OUT/"summary.csv",reports)
                print(h,fold,"complete",flush=True)


if __name__=="__main__":
    main()
