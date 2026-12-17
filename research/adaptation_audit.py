"""Replay local models and quantify sensitivity of median comparisons to object sampling."""
import numpy as np
import joblib
from threadpoolctl import threadpool_limits
from debris.report import read
from research.event_adaptation import DEST, split, state, truth, BASIC, FULL
from research.phase_ml import EVENTS, matrix, rotate, ROOT, CAP, angle
from research.tle_pool import records
from research.catalogue_reference import save_csv


def intervals(a,b):
    rng=np.random.default_rng(42)
    samples=[]
    for _ in range(50):
        idx=rng.integers(0,len(a),size=(100,len(a)))
        samples.extend(np.median(b[idx],axis=1)-np.median(a[idx],axis=1))
    return np.quantile(samples,[.025,.975])


def main():
    rows=records(ROOT/"states-30.csv")
    reports=records(DEST/"summary.csv")
    out=[]
    assert len(reports)==54
    for day in (60,90,120):
        for event in EVENTS:
            folder=DEST/f"{day}-{event}"
            cutoff,train,test,unused=split(rows,event,day)
            saved=read(folder/"split.json")
            assert saved==dict(cutoff=cutoff,train=[r["id"] for r in train],test=[r["id"] for r in test])
            preds=records(folder/"scores.csv")
            assert [(p["id"],p["origin"],p["epoch"]) for p in preds]==[(r["id"],r["origin"],r["epoch"]) for r in test]
            base=matrix(preds,["sgp4_km"]).ravel()
            np.testing.assert_allclose(base,matrix(test,["error_km"]).ravel(),atol=1e-8)
            for model,cols in (("basic",BASIC),("history",FULL),("constant",None)):
                if cols:
                    d=joblib.load(folder/(model+".joblib")).predict(matrix(test,cols))
                else:
                    d=np.full(len(test),np.median(np.clip(angle(state(train),truth(train)),-CAP,CAP)))
                err=np.linalg.norm(rotate(state(test),d)-truth(test),axis=1)
                np.testing.assert_allclose(err,matrix(preds,[model+"_km"]).ravel(),atol=1e-8)
                ref,=[r for r in reports if r["event"]==event and r["model"]==model and int(r["day"])==day]
                assert len(test)==int(ref["scored"]) and int(ref["wins"])==int(sum(err<base))
                np.testing.assert_allclose([np.median(err),np.quantile(err,.9)],[float(ref["median_km"]),float(ref["p90_km"])])
                lo,hi=intervals(base,err)
                out.append(dict(**ref,sgp4_median=np.median(base),sgp4_p90=np.quantile(base,.9),
                                difference_of_medians=np.median(err)-np.median(base),low=lo,high=hi))
    save_csv(DEST/"verified.csv",out)


if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
