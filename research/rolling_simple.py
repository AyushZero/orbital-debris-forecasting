"""Same-budget univariate uncertainty baselines, exploratory only."""
import numpy as np
import joblib
from sklearn.base import clone
from threadpoolctl import threadpool_limits
from pathlib import Path
from research.rolling_audit import key,measure
from research.rolling_eval import threshold,col
from research.rolling_fit import OUT,load,splits,matrix,BASE,TRUTH,save_csv,stamp,fingerprint

DEST=OUT/"simple"


def main():
    DEST.mkdir(exist_ok=True)
    stamp(DEST/"inputs.json",dict(hash=fingerprint([Path(__file__),OUT/"scale.joblib",OUT/"features.csv",
          OUT/"calibration.csv",OUT/"predictions.csv",Path("research/rolling_audit.py")])))
    parts=splits(load(OUT/"features.csv"))
    fit=parts["fit"]
    y=np.linalg.norm(matrix(fit,BASE)[:,:3]-matrix(fit,TRUTH),axis=1)
    cal,test=[load(OUT/(s+".csv")) for s in ("calibration","predictions")]
    by_key={key(r):r for r in parts["cal"]+parts["test"]}
    days=col(test,"day")
    truth=col(test,"sgp4")
    results=[]
    for feature in ("bstar","altitude"):
        def x(rows):
            return abs(matrix(rows,[feature]))
        model=clone(joblib.load(OUT/"scale.joblib")["model"])
        model.fit(x(fit),np.log1p(y))
        def predict(rows):
            return np.maximum(1.,np.expm1(model.predict(x([by_key[key(r)] for r in rows]))))
        factor=threshold(col(cal,"sgp4")/predict(cal))
        radius=factor*predict(test)
        joblib.dump(dict(model=model,factor=factor),DEST/(feature+".joblib"))
        for day in sorted(set(days)):
            i=days==day
            results.append(dict(feature=feature,day=int(day),**measure(truth[i],radius[i])))
        results.append(dict(feature=feature,day="pooled",**measure(truth,radius)))
    save_csv(DEST/"summary.csv",results)
    stamp(DEST/"complete.json",dict(hash=fingerprint([DEST/"summary.csv"])))


if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
