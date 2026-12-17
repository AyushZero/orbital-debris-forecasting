"""Rebuild errors from saved local models and audit the same-object comparisons."""
import csv
import sys
from collections import Counter
from pathlib import Path
import joblib
import numpy as np
from threadpoolctl import threadpool_limits
from debris.prepare import atomic
from debris.report import read
from debris.run import FOLDS
from research.phase_ml import matrix,rotate,OUT,EVENTS,BASIC,FULL
from research.tle_pool import DEST,COLS,records
from research.sgp4_states import ROOT,HORIZONS
from research.catalogue_reference import save_csv,OUT as REFERENCE


def verify_models():
    reports=records(OUT/"summary.csv")
    assert len(reports)==60
    features=records(DEST/"pool.csv")
    counts={}
    for h in HORIZONS:
        rows=records(ROOT/f"states-{h}.csv")
        source=records(REFERENCE/f"events-{h}d.csv")
        valid={r["id"]:r for r in source if r["status"]=="ok"}
        assert len(rows)==len(valid)==len({r["id"] for r in rows})
        for r in rows:
            assert all(r[k]==v for k,v in valid[r["id"]].items())
        if h==30:
            assert [r["id"] for r in rows]==[r["id"] for r in features]
        counts[h]=dict(status=Counter(r["status"] for r in source),
                       smooth_fallback=sum(int(r["smooth_code"])!=0 for r in rows))
        tested=set()
        for event in EVENTS:
            mask=[r["cloud"] in FOLDS[event] for r in rows]
            subset=[r for r,m in zip(rows,mask) if m]
            test_ids=[r["id"] for r in subset]
            assert tested.isdisjoint(test_ids)
            tested.update(test_ids)
            folder=OUT/f"{h}d-{event}"
            preds=records(folder/"predictions.csv")
            assert [(p["id"],p["epoch"]) for p in preds]==[(r["id"],r["epoch"]) for r in subset]
            truth=matrix(subset,["truth_"+k for k in "xyz"])
            states={ref:matrix(subset,[ref+"_"+c for c in "xyzuvw"]) for ref in ("base","smooth")}
            base=matrix(subset,["error_km"]).ravel()
            for model in ("base","smooth","basic","history","combined"):
                if model in states:
                    p=states[model][:,:3]
                else:
                    item=joblib.load(folder/(model+".joblib"))
                    assert item["features"]==(BASIC if model=="basic" else FULL)
                    d=item["model"].predict(matrix(subset,item["features"]))
                    np.testing.assert_allclose(np.clip(d,-.1,.1),matrix(preds,[model+"_rad"]).ravel())
                    p=rotate(states[item["ref"]],d)
                err=np.linalg.norm(p-truth,axis=1)
                np.testing.assert_allclose(err,matrix(preds,[model+"_km"]).ravel(),rtol=1e-12,atol=1e-8)
                report,=[r for r in reports if r["model"]==model and r["event"]==event and int(r["days"])==h]
                assert int(report["scored"])==len(subset) and int(report["train"])==len(rows)-len(subset)
                np.testing.assert_allclose([np.median(err),np.quantile(err,.9),np.median(err-base)],
                    [float(report[k]) for k in ("median_km","p90_km","paired_delta_km")],atol=1e-8)
            if h==30:
                pool=records(DEST/(event+".csv"))
                assert [(r["id"],r["epoch"]) for r in pool]==[(r["id"],r["epoch"]) for r in subset]
                x=[r for r,m in zip(features,mask) if m]
                w=np.clip(joblib.load(DEST/(event+".joblib")).predict(matrix(x,COLS)),0,1)
                np.testing.assert_allclose(w,matrix(pool,["weight"]).ravel())
                shift=matrix(x,["shift"]).ravel()
                for name,weight in (("base",0),("median",1),("half",.5),("learned",w)):
                    err=np.linalg.norm(rotate(states["base"],shift*weight)-truth,axis=1)
                    np.testing.assert_allclose(err,matrix(pool,[name+"_km"]).ravel(),atol=1e-8)
        assert tested==set(valid)
    atomic(ROOT/"models-verified.json",counts)
    print(counts)


def audit_areas():
    with Path("data/raw/space-track/satcat.csv").open(encoding="utf-8-sig",newline="") as f:
        sizes={r["NORAD_CAT_ID"]:r["RCS_SIZE"] or "unknown" for r in csv.DictReader(f)}
    pooled=records(Path("results/energy-area/scores.csv"))
    assert len(pooled)==read(Path("results/energy-area/complete.json"))["count"]==192
    audit=[]
    by_size=[]
    paired=[]
    for fold in EVENTS:
        orig=Path("results/extension")/fold/"n64"
        ls=Path("results/area-extension")/fold
        ids=read(orig/"manifest.json")["ids"]
        fit=records(ls/"scores.csv")
        energy=[r for r in pooled if r["fold"]==fold]
        assert ids==[r["id"] for r in fit]==[r["id"] for r in energy]
        refs={r["id"]:r for r in records(orig/"three-way.csv")}
        assert len(ids)==read(ls/"complete.json")["selected"]==64
        for group,rows in (("arc",fit),("energy",energy)):
            valid=[r for r in rows if r["area"] and (group=="arc" or r["estimate"]=="ok")]
            for size in sorted({sizes[r["id"]] for r in valid}|{"all"}):
                batch=[r for r in valid if size=="all" or sizes[r["id"]]==size]
                a=np.array([float(r["area"]) for r in batch])
                assert np.all((a>=.002)&(a<=.2))
                by_size.append(dict(event=fold,method=group,rcs_size=size,n=len(batch),
                     low=int(sum(a<.00201)),high=int(sum(a>.19999)),median_area=np.median(a)))
            status=Counter(r["status"] for r in rows)
            row=dict(event=fold,method=group,selected=len(rows),estimated=len(valid),
                 fallback=len(rows)-len(valid)-status["short_prefix"],short=status["short_prefix"],
                 missing=status["missing"],failed=sum(v for k,v in status.items() if k.startswith("failed")),
                 scored=status["paired"])
            if group=="energy":
                for scale in ("area30","area","area300"):
                    a=np.array([float(r[scale]) for r in valid])
                    row["bounds_"+scale]=int(sum((a<.00201)|(a>.19999)))
                    row["median_"+scale]=np.median(a)
            audit.append(row)
        for a,b in zip(fit,energy):
            k=a["id"]
            if k not in refs or a["status"]!="paired" or b["status"]!="paired":
                continue
            ref=refs[k]
            assert float(a["epoch"])==float(ref["epoch"])==float(b["epoch"])
            assert float(a["fixed_error_km"])==float(ref["fixed_error_km"])
            paired.append(dict(event=fold,id=k,epoch=ref["epoch"],rcs_size=sizes[k],
                fixed=ref["fixed_error_km"],density=ref["density_error_km"],sgp4=ref["sgp4_km"],
                arc=a["adaptive_error_km"],energy=b["energy_error_km"]))
    save_csv(ROOT/"area-coverage.csv",audit)
    save_csv(ROOT/"area-size.csv",by_size)
    save_csv(ROOT/"area-matched.csv",paired)
    summary=[]
    for event in EVENTS:
        rows=[r for r in paired if r["event"]==event]
        fixed=matrix(rows,["fixed"]).ravel()
        for name in ("fixed","density","sgp4","arc","energy"):
            y=matrix(rows,[name]).ravel()
            summary.append(dict(event=event,model=name,n=len(y),median=np.median(y),
                p90=np.quantile(y,.9),median_delta=np.median(y-fixed),wins=int(sum(y<fixed))))
    save_csv(ROOT/"area-summary.csv",summary)
    print("Common area comparisons",len(paired))


if __name__=="__main__":
    if not __debug__:
        raise ValueError("Run with assertions on")
    with threadpool_limits(limits=1):
        verify_models()
    if "--models-only" not in sys.argv:
        audit_areas()
