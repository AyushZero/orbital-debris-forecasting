"""H14 matched comparisons, paired cluster resampling and chronological checks."""
from collections import Counter
from unittest.mock import patch
from pathlib import Path
import numpy as np
from research import h12
from research.h12_report import replay
from research.h14 import ROOT,read,load,log,seal,digest
from research.h14_geometry import observations,predict
from research.rolling_eval import col
from research.rolling_audit import measure
from research.catalogue_reference import save_csv


def paired_range(y,proposed,base,ids):
    def loss(x):
        return np.maximum(.9*(y-x),.1*(x-y))
    change=loss(proposed)-loss(base)
    _,idx=np.unique(ids,return_inverse=True)
    sums=np.bincount(idx,weights=change)
    counts=np.bincount(idx)
    rng=np.random.default_rng(42)
    sample=rng.integers(0,len(sums),size=(5000,len(sums)))
    draws=sums[sample].sum(1)/counts[sample].sum(1)
    lo,hi=np.quantile(draws,[.025,.975])
    return dict(mean_change=change.mean(),low=lo,high=hi,
                equal_object_change=np.mean(sums/counts))


def main():
    if not __debug__: raise RuntimeError("Enable assertions")
    for path,value in read(ROOT/"protocol.json").items():
        assert digest(Path(path))==value
    groups=read(ROOT/"selected.json")["groups"]
    allrows={}
    coverage=[]
    checks=[]
    for year in (2024,2025):
        folder=ROOT/str(year)
        for path,value in read(folder/"forecast-inputs.json").items():
            assert digest(Path(path))==value
        combined=[]
        for g in groups:
            batch=observations(g,year)
            combined.extend(batch)
            allrows[year,g]=batch
            data=load(folder/(g+".csv"))
            counts=Counter(r["status"] for r in data)
            coverage.append(dict(group=g,year=year,ids=len({r["id"] for r in batch}),
                **{k:counts[k] for k in ("absent","stale","short","missing","invalid","ok")}))
        with patch.object(h12,"OUT",ROOT):
            checks.append(replay(year,combined,h12.tracks(year)))
        log(f"H14f {year} verified {len(combined)} raw errors.")
    results=[]
    windows=[]
    strata=[]
    paired=[]
    for g in groups:
        past=allrows[2024,g]
        test=allrows[2025,g]
        y=col(test,"sgp4")
        pred=predict(g,past,test)
        ids=np.array([r["id"] for r in test])
        known={r["id"] for r in past}
        days=col(test,"day")
        masks=dict(repeated=np.isin(ids,list(known)),high_ecc=col(test,"ecc")>.04302,
                   low_perigee=col(test,"perigee")<450)
        masks.update(new_id=~masks["repeated"],lower_ecc=~masks["high_ecc"],
                     higher_perigee=~masks["low_perigee"])
        save_csv(ROOT/f"{g}-predictions.csv",[dict(id=r["id"],day=r["day"],epoch=r["epoch"],
            error=y[i],**{m:x[i] for m,x in pred.items()}) for i,r in enumerate(test)])
        for m,x in pred.items():
            assert np.isfinite(x).all() and (x>=0).all()
            group_windows=[]
            for day in sorted(set(days)):
                index=days==day
                group_windows.append(dict(event=g,method=m,day=int(day),**measure(y[index],x[index])))
            windows.extend(group_windows)
            stats=measure(y,x)
            results.append(dict(event=g,method=m,ids=len(set(ids)),**stats,
                abs_coverage_gap=abs(stats["coverage"]-.9),
                min_window=min(r["coverage"] for r in group_windows),
                p90_error=np.quantile(y,.9),p90_excess=np.quantile(np.maximum(y-x,0),.9)))
            for scope,index in masks.items():
                row=dict(event=g,method=m,scope=scope,ids=len(set(ids[index])))
                if index.any():
                    row.update(measure(y[index],x[index]))
                else:
                    row.update(n=0)
                strata.append(row)
            for ref in {"bstar_ml":["joint","weather"],"weather":["joint"],
                        "joint_guard":["joint"],"weather_guard":["weather"],
                        "bstar_ml_guard":["bstar_ml","joint_guard","weather_guard"]}.get(m,[]):
                paired.append(dict(event=g,method=m,reference=ref,**paired_range(y,x,pred[ref],ids)))
    macro=[]
    for m in pred:
        rows=[r for r in results if r["method"]==m]
        macro.append(dict(method=m,groups=len(rows),**{k:np.mean([r[k] for r in rows])
            for k in ("loss","coverage","abs_coverage_gap","min_window","median_km")}))
    tables=dict(summary=results,windows=windows,strata=strata,paired=paired,
                macro=macro,coverage=coverage,replay=checks)
    for key,rows in tables.items():
        save_csv(ROOT/(key+".csv"),rows)
    seal(ROOT/"complete.json",dict(script=digest(Path(__file__)),
        tables={k:digest(ROOT/(k+".csv")) for k in tables},
        predictions={g:digest(ROOT/f"{g}-predictions.csv") for g in groups}))


if __name__=="__main__":
    main()

