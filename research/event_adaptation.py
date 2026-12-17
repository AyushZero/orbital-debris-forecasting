"""Chronologically separated, within-event adaptation with a seven-day label embargo."""
from pathlib import Path
import joblib
import numpy as np
from threadpoolctl import threadpool_limits
from sklearn.ensemble import HistGradientBoostingRegressor
from debris.run import FOLDS, fingerprint
from debris.prepare import DATES,DAY,utc,atomic
from debris.report import read
from research.phase_ml import BASIC,FULL,CAP,EVENTS,ROOT,OUT,angle,rotate,matrix
from research.tle_pool import records
from research.catalogue_reference import save_csv

DEST=ROOT/"adaptation"


def split(rows,event,days):
    dates={DATES[c] for c in FOLDS[event]}
    assert len(dates)==1
    cutoff=utc(dates.pop())+days*DAY
    group=[r for r in rows if r["cloud"] in FOLDS[event]]
    train=[r for r in group if float(r["epoch"])<=cutoff-7*DAY]
    test=[r for r in group if float(r["origin"])>=cutoff]
    assert not {r["id"] for r in train}&{r["id"] for r in test}
    assert max(float(r["epoch"]) for r in train)+7*DAY<=min(float(r["origin"]) for r in test)
    return cutoff,train,test,len(group)-len(train)-len(test)


def state(rows):
    return matrix(rows,["base_"+k for k in "xyzuvw"])


def truth(rows):
    return matrix(rows,["truth_"+k for k in "xyz"])


def run(rows,event,day,folder):
    cutoff,train,test,unused=split(rows,event,day)
    atomic(folder/"split.json",dict(cutoff=cutoff,train=[r["id"] for r in train],test=[r["id"] for r in test]))
    cross={r["id"]:r for r in records(OUT/("30d-"+event)/"predictions.csv")}
    y=np.clip(angle(state(train),truth(train)),-CAP,CAP)
    predictions=dict(sgp4=np.zeros(len(test)),constant=np.full(len(test),np.median(y)))
    for key,cols in (("basic",BASIC),("history",FULL)):
        model=HistGradientBoostingRegressor(loss="absolute_error",max_iter=80,learning_rate=.05,
            max_leaf_nodes=7,min_samples_leaf=40,l2_regularization=1.,early_stopping=False,random_state=42)
        model.fit(matrix(train,cols),y)
        joblib.dump(model,folder/(key+".joblib"))
        predictions[key]=model.predict(matrix(test,cols))
        predictions["cross_"+key]=np.array([float(cross[r["id"]][key+"_rad"]) for r in test])
    result=[]
    output=[{k:r[k] for k in ("id","origin","epoch","cloud")} for r in test]
    base=matrix(test,["error_km"]).ravel()
    for name,d in predictions.items():
        e=np.linalg.norm(rotate(state(test),d)-truth(test),axis=1)
        if name=="sgp4":
            np.testing.assert_allclose(e,base,atol=1e-8)
            base=e
        if name.startswith("cross_"):
            np.testing.assert_allclose(e,[float(cross[r["id"]][name[6:]+"_km"]) for r in test],atol=1e-8)
        for r,error,a in zip(output,e,d):
            r[name+"_km"]=error
            r[name+"_rad"]=np.clip(a,-CAP,CAP)
        result.append(dict(day=day,event=event,local_train=len(train),excluded=unused,scored=len(test),
            model=name,median_km=np.median(e),p90_km=np.quantile(e,.9),wins=int(sum(e<base)),
            median_delta_km=np.median(e-base),worse_over_100km=int(sum(e-base>100))))
    save_csv(folder/"scores.csv",output)
    atomic(folder/"complete.json",result)
    return result


def main():
    DEST.mkdir(exist_ok=True)
    src=ROOT/"states-30.csv"
    paths=[src,Path(__file__),Path("research/phase_ml.py"),Path("debris/prepare.py"),Path("debris/run.py")]
    cfg=dict(hash=fingerprint(paths+[OUT/("30d-"+f)/"predictions.csv" for f in EVENTS]))
    stamp=DEST/"manifest.json"
    if stamp.exists() and read(stamp)!=cfg:
        raise ValueError("Changed inputs")
    atomic(stamp,cfg)
    rows=records(src)
    results=[]
    with threadpool_limits(limits=1):
        for day in (90,60,120):
            for event in EVENTS:
                folder=DEST/f"{day}-{event}"
                folder.mkdir(exist_ok=True)
                done=folder/"complete.json"
                results.extend(read(done) if done.exists() else run(rows,event,day,folder))
                save_csv(DEST/"summary.csv",results)


if __name__=="__main__":
    main()
