"""H07 frozen-model transfer, cached by window."""
import json,sys
from pathlib import Path
from collections import defaultdict,Counter
from unittest.mock import patch
import joblib
import numpy as np
from threadpoolctl import threadpool_limits
from sgp4.api import Satrec
from research.confirm_times import ROOT,OLD,DAY,START,DAYS,load,save,seal,digest
from research.rolling_sgp4 import CLEAN,read,inputs,predict,KEYS,FULL
from research.rolling_eval import (ARMS,BASE,matrix,col,threshold,radii,choose,before,forecast,
                                   summarize,fingerprint)
from research.rolling_audit import measure
from research import rolling_rank

PRIMARY=("noaa16","cosmos1275","fregat")
RULES=rolling_rank.RULES


def log(msg):
    print(msg,flush=True)
    with Path("TASKS.md").open("a",encoding="utf8") as f:
        f.write("\n- "+msg+"\n")


def setup():
    files=[OLD/(m+".joblib") for m in ARMS]+[OLD/"split.csv",OLD/"fit.json"]
    assert fingerprint(files)==read(OLD/"fitted.json")["hash"]
    assert fingerprint([OLD/(k+".csv") for k in ("calibration","predictions","metrics","intervals")])==read(OLD/"complete.json")["hash"]
    models={m:joblib.load(OLD/(m+".joblib"))["model"] for m in ARMS}
    cal=load(OLD/"calibration.csv")
    keyed={(r["event"],r["day"],r["id"]):r for r in load(OLD/"features.csv") if r["split"]=="cal"}
    cf=[keyed[r["event"],r["day"],r["id"]] for r in cal]
    rank={}
    for arm,model,fields in (("frozen",models["scale"],KEYS),
            ("history",joblib.load(OLD/"audit/history_scale.joblib"),FULL)):
        scale=np.maximum(1.,np.expm1(model.predict(matrix(cf,fields))))
        rank[arm]=(model,fields,threshold(col(cal,"sgp4")/scale))
    simple={m:joblib.load(OLD/f"simple/{m}.joblib") for m in ("bstar","altitude")}
    return read(CLEAN/"weather.json"),models,rank,simple,cal


def ranking(rows,scores,day,rules):
    labels={r["id"]:float(r["sgp4"]) for r in scores}
    valid=[r for r in rows if r["id"] in labels]
    k=int(np.ceil(.1*len(rows)))
    worst=sorted(valid,key=lambda r:-labels[r["id"]])[:int(np.ceil(.1*len(valid)))]
    ids={r["id"] for r in worst}
    result=[]
    for m in rules:
        selected={r["id"] for r in rows if int(r[m+"_rank"])<=k}
        assert len(selected)==k
        result.append(dict(day=day,method=m,issued=len(rows),slots=k,observed=len(valid),
            unknown=len(selected-set(labels)),large=len(ids),hits=len(selected&ids),expected=k*len(ids)/len(rows)))
    return result


def comparison(rows,day):
    metrics,intervals=summarize(rows,day)
    error=col(rows,"sgp4")
    for r in metrics:
        delta=col(rows,r["method"])-error
        r.update(wins_mm=int(sum(delta< -1e-6)),ties_mm=int(sum(abs(delta)<=1e-6)))
    for m in ("history","bstar","altitude"):
        x=col(rows,"radius_"+m)
        stats=measure(error,x)
        intervals.append(dict(window=day,method="sgp4",rule=m,n=len(rows),covered=int(sum(error<=x)),
                         coverage=stats["coverage"],median_radius=stats["median_km"],quantile_loss=stats["loss"]))
    return metrics,intervals


def run(g,context,addon=None):
    weather,models,rank,simple,cal=context
    src=ROOT/g
    folder=src/"evaluation"
    folder.mkdir(exist_ok=True)
    meta=read(src/"coverage.json")
    assert meta["passes"] and meta["elements"]==digest(src/"elements.csv") and meta["timing"]==digest(src/"timing.csv")
    assert read(ROOT/"protocol.json")["CONFIRM_PROTOCOL.md"]==digest(Path("CONFIRM_PROTOCOL.md"))
    files=[Path(__file__),Path("CONFIRM_PROTOCOL.md"),src/"coverage.json",CLEAN/"weather.json",
           *[Path("research")/(m+".py") for m in ("rolling_rank","rolling_sgp4","rolling_eval","phase_ml","sgp4_states","confirm_times","confirm_inventory")],
           OLD/"audit/history_scale.joblib",OLD/"simple/bstar.joblib",OLD/"simple/altitude.joblib",OLD/"fitted.json",OLD/"complete.json"]
    if addon:
        files.extend(addon.sources())
    seal(folder/"manifest.json",{p.as_posix():digest(p) for p in files})
    tracks=defaultdict(lambda:([],[]))
    for r in load(src/"elements.csv"):
        times,sats=tracks[r["id"]]
        times.append(float(r["epoch"]))
        sats.append(Satrec.twoline2rv(r["one"],r["two"]))
    tracks={k:(np.array(t),s) for k,(t,s) in tracks.items()}
    rules=(*RULES,*addon.RULES) if addon else RULES
    batches={}
    for day in DAYS:
        path=folder/str(day)
        path.mkdir(exist_ok=True)
        out=path/"issued.csv"
        if not out.exists():
            # Original issue routine only consults the archive start in this mapping.
            with patch.dict(rolling_rank.START,{"cz6a":START}):
                issued,failed=rolling_rank.issue(tracks,day,weather,rank)
            if addon: addon.apply(issued)
            seal(path/"abstained.json",failed)
            save(out,issued)
        seal(path/"issued.json",dict(hash=digest(out),failed=digest(path/"abstained.json")))
        batches[day]=load(out)
    log(f"{g} nine issuance files frozen before reference join. Resume python -m research."+
        ("confirm_blend" if addon else "confirm_eval primary"))
    reference=load(src/"timing.csv")
    windows=[]
    metrics,intervals,budget,coverage=[],[],[],[]
    for day,issued in batches.items():
        path=folder/str(day)
        timing=[r for r in reference if int(r["day"])==day]
        eligible={r["id"] for r in timing if r["status"] in ("missing","matched")}
        failed={r["id"] for r in read(path/"abstained.json")}
        assert eligible=={r["id"] for r in issued}|failed and len(eligible)==len(issued)+len(failed)
        origin=min(col(issued,"origin"))
        assert max(col(cal,"epoch"))+5*DAY<=origin
        past=before(windows,origin)
        d=dict(day=day,choice=choose(past),n_past=len(past),origin=float(origin),
               latest=float(max(col(past,"epoch"))) if past else None,factors=radii(cal,past))
        seal(path/"decision.json",d)
        dest=path/"scores.csv"
        if not dest.exists():
            sample=[]
            rejected=[]
            for r in timing:
                if r["status"]!="matched": continue
                k=r["id"]
                t,s=tracks[k]
                i,j=np.searchsorted(t,[float(r["origin"]),float(r["epoch"])])
                assert t[i]==float(r["origin"]) and t[j]==float(r["epoch"]) and i<j
                result=inputs(t[:i+1],s[:i+1],i,s[j],weather)
                truth=predict(s[j],s[j])
                if result is None or truth is None:
                    rejected.append(k)
                    continue
                base,feat=result
                sample.append(dict(event=g,id=k,day=day,origin=t[i],epoch=t[j],**feat,
                    **dict(zip(BASE,base)),**dict(zip(("truth_x","truth_y","truth_z"),truth[:3]))))
            seal(path/"rejected.json",rejected)
            scores=forecast(sample,models,d)
            controls={"history":rank["history"][2]*np.maximum(1.,np.expm1(rank["history"][0].predict(matrix(sample,FULL))))}
            for m,obj in simple.items():
                controls[m]=obj["factor"]*np.maximum(1.,np.expm1(obj["model"].predict(abs(matrix(sample,[m])))))
            for i,r in enumerate(scores):
                r.update({"radius_"+m:x[i] for m,x in controls.items()})
            save(dest,scores)
        seal(path/"scored.json",dict(hash=digest(dest),rejected=digest(path/"rejected.json")))
        scores=load(dest)
        c=Counter(r["status"] for r in timing)
        assert len(scores)+len(read(path/"rejected.json"))==c["matched"]
        coverage.append(dict(day=day,members=len(timing),absent=c["absent"],stale=c["stale"],short=c["short"],
            missing=c["missing"],invalid=c["matched"]-len(scores),scored=len(scores),issued=len(issued),
            abstained=len(failed),choice=d["choice"],hindcast_missing=sum(r["has_hind"]=="0" for r in scores),
            smooth_fallback=sum(int(r["smooth_missing"]) for r in scores),consensus_fallback=sum(int(r["consensus_missing"]) for r in scores)))
        windows.append(scores)
        budget.extend(ranking(issued,scores,day,rules))
        a,b=comparison(scores,day)
        metrics.extend(a)
        intervals.extend(b)
    allrows=sum(windows,[])
    a,b=comparison(allrows,"pooled")
    for m in rules:
        group=[r for r in budget if r["method"]==m]
        budget.append(dict(day="pooled",method=m,**{k:sum(r[k] for r in group) for k in group[0] if k not in ("method","day")}))
    tables=dict(metrics=metrics+a,intervals=intervals+b,ranking=budget,coverage=coverage,predictions=allrows)
    for name,rows in tables.items():
        save(folder/(name+".csv"),rows)
    seal(folder/"complete.json",dict(n=len(allrows),ids=len({r["id"] for r in allrows}),
        hashes={name:digest(folder/(name+".csv")) for name in tables}))
    log(f"{g} evaluation complete. {len(allrows)} pairs in {folder}.")


if __name__=="__main__":
    if sys.argv[1:]!=["primary"] or not __debug__: raise ValueError("Specify primary with assertions")
    with threadpool_limits(limits=1):
        context=setup()
        for g in PRIMARY:
            run(g,context)
