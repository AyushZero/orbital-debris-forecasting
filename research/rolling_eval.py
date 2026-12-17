"""Forecast selection uses only earlier, fully matured windows."""
from pathlib import Path
import joblib
import numpy as np
from threadpoolctl import threadpool_limits
from debris.run import fingerprint
from debris.prepare import atomic
from research.rolling_fit import ARMS,BASE,TRUTH,splits
from research.rolling_sgp4 import OUT,DAY,read,load,save_csv,stamp
from research.phase_ml import matrix,rotate,CAP

RAW="sgp4"
OPTIONS=(RAW,"smooth","consensus","history","enhanced")
METHODS=(*OPTIONS,"adaptive")
RULES=("constant","frozen","rolling")


def col(rows,key):
    return np.array([float(r[key]) for r in rows])


def q90(x):
    return np.quantile(x,.9)


def threshold(x):
    k=int(np.ceil(.9*(len(x)+1)))
    if k>len(x):
        raise ValueError("Insufficient calibration observations")
    return float(np.sort(x)[k-1])


def choose(past):
    if len(past)<20:
        return RAW
    base=col(past,RAW)
    choices=[m for m in OPTIONS[1:] if np.median(col(past,m))<=.95*np.median(base)
             and q90(col(past,m))<=q90(base)]
    return min(choices,key=lambda m:np.median(col(past,m)),default=RAW)


def before(windows,origin):
    rows=[r for w in windows[-2:] for r in w]
    if rows and max(col(rows,"epoch"))+5*DAY>origin:
        raise ValueError("Label embargo violated")
    return rows


def radii(cal,past):
    values={}
    for arm in (RAW,"adaptive"):
        values[arm+"_constant"]=threshold(col(cal,arm))
        for rule,batch in (("frozen",cal),("rolling",past if len(past)>=20 else cal)):
            values[arm+"_"+rule]=threshold(col(batch,arm)/col(batch,"scale"))
    return values


def forecast(rows,models,decision):
    base=matrix(rows,BASE)
    delta={RAW:np.zeros(len(rows)),**{k:col(rows,k) for k in ("smooth","consensus")}}
    for key,model in models.items():
        pred=model.predict(matrix(rows,ARMS[key]))
        if key=="scale":
            scale=np.maximum(1.,np.expm1(pred))
        else:
            delta[key]=pred
    delta["adaptive"]=delta[decision["choice"]]
    positions={m:rotate(base,d) for m,d in delta.items()}
    # First use of labels for this window after the policy and predictions are frozen.
    truth=matrix(rows,TRUTH)
    errors={m:np.linalg.norm(p-truth,axis=1) for m,p in positions.items()}
    assert np.isfinite(list(errors.values())).all() and np.isfinite(scale).all()
    result=[]
    for i,r in enumerate(rows):
        row={k:r[k] for k in ("event","day","id","origin","epoch","has_hind","consensus_missing","smooth_missing","invalid_members")}
        row.update(choice=decision["choice"],scale=float(scale[i]))
        for m in METHODS:
            row[m]=float(errors[m][i])
            row[m+"_rad"]=float(np.clip(delta[m][i],-CAP,CAP))
        for key,value in decision["factors"].items():
            row[key]=float(value*(1 if key.endswith("constant") else scale[i]))
        result.append(row)
    return result


def summarize(rows,window):
    base=col(rows,RAW)
    metrics=[]
    intervals=[]
    for m in METHODS:
        x=col(rows,m)
        changes=x-base
        by_id={}
        for r,v in zip(rows,changes):
            by_id.setdefault(r["id"],[]).append(v)
        metrics.append(dict(window=window,method=m,n=len(x),ids=len(by_id),median=np.median(x),p90=q90(x),
            delta=np.median(x)-np.median(base),paired=np.median(changes),object_median=np.median([np.median(v) for v in by_id.values()]),
            wins=int(sum(x<base)),ties=int(sum(x==base)),worse100=int(sum(changes>100))))
        if m in (RAW,"adaptive"):
            for rule in RULES:
                rad=col(rows,m+"_"+rule)
                loss=np.maximum(.9*(x-rad),.1*(rad-x))
                intervals.append(dict(window=window,method=m,rule=rule,n=len(x),covered=int(sum(x<=rad)),
                    coverage=np.mean(x<=rad),median_radius=np.median(rad),quantile_loss=np.mean(loss)))
    return metrics,intervals


def main():
    files=[OUT/(k+".joblib") for k in ARMS]+[OUT/"split.csv",OUT/"fit.json"]
    assert fingerprint(files)==read(OUT/"fitted.json")["hash"]
    assert read(OUT/"prepared.json")["hash"]==fingerprint([OUT/"features.csv",OUT/"coverage.csv"])
    stamp(OUT/"policy.json",dict(hash=fingerprint(files+[Path(__file__),Path("research/rolling_fit.py"),
        Path("research/rolling_sgp4.py"),Path("research/phase_ml.py"),OUT/"features.csv"])))
    parts=splits(load(OUT/"features.csv"))
    assert {k:len(v) for k,v in parts.items()}==read(OUT/"fit.json")["counts"]
    models={k:joblib.load(OUT/(k+".joblib"))["model"] for k in ARMS}
    cal=[]
    test=[]
    metrics=[]
    intervals=[]
    for stage in ("cal","test"):
        for group in sorted({r["event"] for r in parts[stage]}):
            subset=[r for r in parts[stage] if r["event"]==group]
            windows=[]
            for day in sorted({int(r["day"]) for r in subset}):
                sample=[r for r in subset if int(r["day"])==day]
                past=before(windows,min(col(sample,"origin")))
                d=dict(event=group,day=day,choice=choose(past),n_past=len(past),
                       latest_label=max(col(past,"epoch")) if past else None,
                       first_origin=min(col(sample,"origin")),factors=radii(cal,past) if stage=="test" else {})
                path=OUT/f"{group}-{day}"
                path.mkdir(exist_ok=True)
                stamp(path/"decision.json",d)
                dest=path/"predictions.csv"
                if not dest.exists():
                    save_csv(dest,forecast(sample,models,d))
                scores=load(dest)
                assert [(r["id"],r["epoch"]) for r in sample]==[(r["id"],r["epoch"]) for r in scores]
                stamp(path/"complete.json",dict(hash=fingerprint([dest]),n=len(scores)))
                windows.append(scores)
                if stage=="cal":
                    cal.extend(scores)
                else:
                    test.extend(scores)
                    a,b=summarize(scores,day)
                    metrics.extend(a)
                    intervals.extend(b)
                    save_csv(OUT/"metrics.csv",metrics)
                    save_csv(OUT/"intervals.csv",intervals)
            if stage=="cal":
                save_csv(OUT/"calibration.csv",cal)
    a,b=summarize(test,"pooled")
    for r in a:
        r["mean_window_delta"]=np.mean([v["delta"] for v in metrics if v["method"]==r["method"]])
    save_csv(OUT/"predictions.csv",test)
    save_csv(OUT/"metrics.csv",metrics+a)
    save_csv(OUT/"intervals.csv",intervals+b)
    stamp(OUT/"complete.json",dict(cal=len(cal),test=len(test),hash=fingerprint([OUT/(k+".csv")
        for k in ("calibration","predictions","metrics","intervals")])))
    print(read(OUT/"complete.json"))


if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
