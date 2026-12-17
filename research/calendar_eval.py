"""Annual rolling comparisons. Freeze a decision before each window."""
import joblib
import numpy as np
from threadpoolctl import threadpool_limits
from research.calendar_fit import OUT,CK,raw,rows,scale,Path,read,seal,digest,DAY,save,load
from research.calendar_data import DAYS,YEARS,log
from research.confirm_eval import setup,forecast,choose,before,radii,measure,col,matrix,FULL,BASE,OLD
from research.confirm_report import simple_gate
from research.phase_ml import rotate


def evaluate(batch,decision,ctx,historical,meta):
    _,models,rank,simple,cal=ctx
    y=raw(batch)
    pred={"sgp4":y}
    for m in ("smooth","consensus"):
        p=rotate(matrix(batch,BASE),col(batch,m))
        pred[m]=np.linalg.norm(p-matrix(batch,["truth_x","truth_y","truth_z"]),axis=1)
    pred["restricted"]=pred[decision["restricted"]]
    if decision["modern"]:
        full=forecast(batch,models,decision)
        np.testing.assert_allclose(col(full,"sgp4"),y,atol=1e-6)
        for m in ("enhanced","history","adaptive","sgp4_constant","sgp4_frozen","sgp4_rolling"):
            pred[m]=col(full,m)
        pred["radius_history"]=scale(rank["history"][0],batch)*rank["history"][2]
        for name,obj in simple.items():
            pred["radius_"+name]=obj["factor"]*np.maximum(1.,np.expm1(obj["model"].predict(abs(matrix(batch,[name])))))
        pred["radius_early"]=scale(historical,batch)*meta["factor"]
        pred["constant_early"]=np.full(len(y),meta["constant"])
    assert np.isfinite(list(pred.values())).all()
    return [dict(**{k:r[k] for k in ("year","event","day","id","origin","epoch","ecc","perigee","max_gap","age","checks","has_hind")},
                 **{k:v[i] for k,v in pred.items()}) for i,r in enumerate(batch)]


def describe(data,window):
    y=col(data,"sgp4")
    methods=["sgp4","smooth","consensus","restricted","history","enhanced","adaptive"]
    result=[]
    for m in methods:
        if m not in data[0]: continue
        x=col(data,m)
        result.append(dict(window=window,method=m,pairs=len(y),ids=len({r["id"] for r in data}),
            median=np.median(x),p90=np.quantile(x,.9),delta=np.median(x)-np.median(y),
            change_pct=100*(np.median(x)/np.median(y)-1),paired=np.median(x-y),
            wins=int(sum(x-y< -1e-6)),ties=int(sum(abs(x-y)<=1e-6)),worse100=int(sum(x-y>100))))
    unc=[dict(window=window,method=m,**measure(y,col(data,m))) for m in data[0]
         if m.startswith(("sgp4_","radius_","constant_"))]
    return result,unc


def main():
    ctx=setup()
    net=joblib.load(CK)
    meta=read(OUT/"fit.json")
    assert digest(CK)==meta["model"]
    paths=[Path(__file__),OUT/"fit.json",Path("research/calendar_fit.py"),Path("research/confirm_report.py"),
           Path("research/confirm_eval.py"),Path("research/rolling_eval.py"),OLD/"complete.json",OLD/"fitted.json",
           OLD/"audit/history_scale.joblib",OLD/"simple/altitude.joblib",OLD/"simple/bstar.joblib",
           *[OUT/str(y)/"data.json" for y in YEARS]]
    seal(OUT/"eval-inputs-v2.json",{p.as_posix():digest(p) for p in paths})
    for year in YEARS:
        for g,group in rows(year).items():
            folder=OUT/str(year)/g
            folder.mkdir(exist_ok=True)
            modern=year>=2024
            cal=ctx[-1]
            windows=[]
            metrics=[]
            intervals=[]
            stats=[]
            for day in DAYS:
                current=[r for r in group if int(r["day"])==day]
                batch=[r for r in current if r["status"]=="ok"]
                stats.append(dict(day=day,eligible=len(batch),small=int(len(batch)<20),
                    **{k:sum(r["status"]==k for r in current) for k in ("absent","stale","short","missing","invalid")}))
                if not batch: continue
                earliest=min(col(batch,"origin"))
                if modern:
                    assert max(meta["last_label"],max(col(cal,"epoch")))+5*DAY<=earliest
                past=before(windows,earliest)
                decision=dict(restricted=simple_gate(past),modern=modern,n_prior=len(past),origin=earliest)
                if modern: decision.update(choice=choose(past),factors=radii(cal,past))
                seal(folder/f"decision-{day}.json",decision)
                dest=folder/f"scores-{day}.csv"
                if not dest.exists(): save(dest,evaluate(batch,decision,ctx,net,meta))
                seal(folder/f"receipt-{day}.json",dict(hash=digest(dest)))
                scores=load(dest)
                assert [(r["id"],r["epoch"]) for r in batch]==[(r["id"],r["epoch"]) for r in scores]
                np.testing.assert_allclose(raw(batch),col(scores,"sgp4"),atol=1e-7)
                if modern:
                    model,fields,factor=ctx[2]["frozen"]
                    scale_values=np.maximum(1.,np.expm1(model.predict(matrix(batch,fields))))
                    np.testing.assert_allclose(col(scores,"sgp4_frozen")/factor,scale_values,rtol=1e-12)
                    for r,v in zip(scores,scale_values):
                        r["scale"]=float(v)
                stats[-1].update(restricted=decision["restricted"],full=decision.get("choice",""))
                windows.append(scores)
                a,b=describe(scores,day)
                metrics.extend(a)
                intervals.extend(b)
            joined=sum(windows,[])
            a,b=describe(joined,"pooled")
            tables=dict(coverage=stats,metrics=metrics+a,predictions=joined)
            if modern: tables["intervals"]=intervals+b
            for name,table in tables.items(): save(folder/(name+".csv"),table)
            receipt=folder/"complete.json"
            fresh=not receipt.exists()
            seal(receipt,dict(n=len(joined),tables={name:digest(folder/(name+".csv")) for name in tables}))
            if fresh: log(f"H09f {year} {g} complete, {len(joined)} pairs. Resume python -m research.calendar_eval.")


if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
