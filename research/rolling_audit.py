"""Post hoc uncertainty controls and within-window triage of large discrepancies."""
import joblib
import numpy as np
from threadpoolctl import threadpool_limits
from sklearn.base import clone
from research.rolling_fit import OUT,BASE,TRUTH,FULL,matrix,splits,load,save_csv,read,stamp,fingerprint,Path
from research.rolling_eval import threshold,col,METHODS,choose,before,radii,rotate

DEST=OUT/"audit"


def key(r):
    return r["event"],r["day"],r["id"]


def measure(y,radius):
    residual=y-radius
    return dict(n=len(y),coverage=float(np.mean(residual<=0)),median_km=float(np.median(radius)),
                loss=float(np.maximum(.9*residual,-.1*residual).mean()))


def scale(rows,model):
    r=np.linalg.norm(matrix(rows,BASE)[:,:3],axis=1)
    return dict(history=np.maximum(1.,np.expm1(model.predict(matrix(rows,FULL)))),
                bstar_shift=np.maximum(1.,2*r*abs(np.sin(np.clip(col(rows,"smooth"),-.1,.1)/2))))


def verify(part,rows,cal):
    by_key={key(r):r for r in part}
    assert len(by_key)==len(rows)==len({key(r) for r in rows})
    features=[by_key[key(r)] for r in rows]
    base,truth=matrix(features,BASE),matrix(features,TRUTH)
    for m in METHODS:
        np.testing.assert_allclose(np.linalg.norm(rotate(base,col(rows,m+"_rad"))-truth,axis=1),
                                   col(rows,m),rtol=1e-12,atol=1e-8)
    for event in {r["event"] for r in rows}:
        windows=[]
        for day in sorted({int(r["day"]) for r in rows if r["event"]==event}):
            sample=[r for r in rows if r["event"]==event and int(r["day"])==day]
            past=before(windows,min(col(sample,"origin")))
            selected=choose(past)
            assert all(r["choice"]==selected and r["adaptive"]==r[selected] for r in sample)
            if cal:
                for k,v in radii(cal,past).items():
                    np.testing.assert_allclose(col(sample,k),v*(1 if k.endswith("constant") else col(sample,"scale")))
            windows.append(sample)
    return features


def main():
    DEST.mkdir(exist_ok=True)
    files=[OUT/(k+".csv") for k in ("calibration","predictions","metrics","intervals")]
    assert read(OUT/"complete.json")["hash"]==fingerprint(files)
    stamp(DEST/"inputs.json",dict(hash=fingerprint([*files,Path(__file__),OUT/"features.csv",OUT/"scale.joblib"])))
    parts=splits(load(OUT/"features.csv"))
    train=parts["fit"]
    cal,test=map(load,files[:2])
    cf=verify(parts["cal"],cal,None)
    tf=verify(parts["test"],test,cal)
    ck=DEST/"history_scale.joblib"
    if not ck.exists():
        model=clone(joblib.load(OUT/"scale.joblib")["model"])
        y=np.linalg.norm(matrix(train,BASE)[:,:3]-matrix(train,TRUTH),axis=1)
        model.fit(matrix(train,FULL),np.log1p(y))
        joblib.dump(model,ck.with_suffix(".part"))
        ck.with_suffix(".part").replace(ck)
    model=joblib.load(ck)
    cal_scale=scale(cf,model)
    forecasts={k:col(test,"sgp4_"+k) for k in ("constant","frozen","rolling")}
    for k,x in scale(tf,model).items():
        forecasts[k]=x*threshold(col(cal,"sgp4")/cal_scale[k])
    y=col(test,"sgp4")
    days=col(test,"day").astype(int)
    table=[]
    for name,x in forecasts.items():
        hits=slots=0
        for day in np.unique(days):
            i=np.flatnonzero(days==day)
            count=int(np.ceil(.1*len(i)))
            worst=i[np.argsort(-y[i],kind="stable")[:count]]
            top=i[np.argsort(-x[i],kind="stable")[:count]]
            n=len(set(worst)&set(top))
            hits+=n
            slots+=count
            table.append(dict(rule=name,day=day,**measure(y[i],x[i]),slots=count,hits=n if name!="constant" else ""))
        table.append(dict(rule=name,day="pooled",**measure(y,x),slots=slots,hits=hits if name!="constant" else ""))
    save_csv(DEST/"controls.csv",table)
    save_csv(DEST/"radii.csv",[dict(id=r["id"],day=r["day"],error=y[i],**{k:x[i] for k,x in forecasts.items()})
                              for i,r in enumerate(test)])
    strata=[]
    for k,x in forecasts.items():
        if k=="constant":
            continue
        for j,i in enumerate(np.array_split(np.argsort(x,kind="stable"),5)):
            strata.append(dict(rule=k,quintile=j+1,**measure(y[i],x[i])))
    save_csv(DEST/"strata.csv",strata)
    ties=[]
    for m in METHODS:
        d=col(test,m)-y
        ties.append(dict(method=m,wins=int(sum(d< -1e-6)),ties=int(sum(abs(d)<=1e-6)),losses=int(sum(d>1e-6))))
    save_csv(DEST/"millimetre_ties.csv",ties)
    stamp(DEST/"complete.json",dict(n=len(test),hash=fingerprint(sorted(DEST.glob("*.csv")))))
    print("Replayed",len(test),"test and",len(cal),"calibration forecasts")


if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
