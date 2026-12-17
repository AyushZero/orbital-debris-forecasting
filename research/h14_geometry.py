"""H14 cross-launch residual learning with prior-year window stress tests."""
from pathlib import Path
from functools import lru_cache
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits
from research.h14 import ROOT,read,digest,seal,load,log
from research import h13_geometry as old
from research.h13_geometry import multipliers,threshold,col,calibration


def observations(group,year):
    folder=ROOT/str(year)
    path=folder/(group+".csv")
    receipt=read(folder/(group+"-scores.json"))
    assert digest(path)==receipt["table"]
    rows=[r for r in load(path) if r["status"]=="ok"]
    assert len(rows)==receipt["matched"]==len({(r["day"],r["id"]) for r in rows})
    return rows


def features(rows,extra):
    x=[col(rows,k) for k in ("ecc","perigee","altitude","flux","ap","kp","age","max_gap","nobs")]
    if extra:
        b,m,s,d=[col(rows,k) for k in ("bstar","median_b","mad_b","drift_b")]
        x.extend([b,m,s,d,abs(b),abs(b-m),s/(abs(m)+1e-7),(b-m)/(abs(m)+s+1e-7),b*m<0])
    return np.column_stack(x)


@lru_cache(None)
def fit():
    rows=[]
    sources={}
    for g in read(old.ROOT/"selected.json")["groups"]:
        rows.extend(old.observations(g,2024))
        sources[g]=digest(old.ROOT/"2024"/(g+".csv"))
    assert not {r["id"].zfill(5) for r in rows}.intersection(r["id"] for r in load(ROOT/"members.csv"))
    target=np.log((1+col(rows,"sgp4"))/col(rows,"sgp4_frozen"))
    models={}
    for name in ("weather","bstar_ml"):
        models[name]=HistGradientBoostingRegressor(loss="quantile",quantile=.9,
            max_iter=80,learning_rate=.05,max_leaf_nodes=7,min_samples_leaf=40,
            l2_regularization=1.,early_stopping=False,random_state=42).fit(features(rows,name=="bstar_ml"),target)
    return models,dict(sources=sources,n=len(rows),latest=float(max(col(rows,"epoch"))))


def radii(rows):
    base=col(rows,"sgp4_frozen")
    result={"joint":base}
    for name,model in fit()[0].items():
        log_factor=model.predict(features(rows,name=="bstar_ml"))
        result[name]=base*np.exp(np.clip(log_factor,-np.log(4),np.log(4)))
    return result


def coords(rows):
    return np.column_stack([col(rows,k) for k in ("ecc","perigee")])


def guard(days,geometry,errors,base):
    folds={}
    for day in np.unique(days):
        held=days==day
        if held.sum()<9:
            continue
        scale=multipliers(geometry[~held],errors[~held]/base[~held],geometry[held])
        folds[str(int(day))]=threshold(errors[held]/(base[held]*scale))
    if len(folds)<2:
        raise ValueError("Too few windows for second-largest statistic")
    return dict(folds=folds,factor=max(1.,sorted(folds.values())[-2]))


def freeze():
    guards={}
    for g in read(ROOT/"selected.json")["groups"]:
        past=observations(g,2024)
        params=read(ROOT/"2024"/(g+"-calibration.json"))
        assert params["source"]==digest(ROOT/"2024"/(g+".csv"))
        guards[g]=dict(source=params["source"],rules={name:guard(col(past,"day"),coords(past),
            col(past,"sgp4"),x) for name,x in radii(past).items()})
        seal(ROOT/(g+"-guards.json"),guards[g])
    seal(ROOT/"geometry.json",dict(script=digest(Path(__file__)),dependency=digest(Path(old.__file__)),
        training=fit()[1],groups=guards))
    log("H14d 2024 models and cross-validated guards sealed. Next python -m research.h14 2025.")


def predict(group,past,test):
    manifest=read(ROOT/"geometry.json")
    assert manifest["script"]==digest(Path(__file__)) and manifest["dependency"]==digest(Path(old.__file__))
    with threadpool_limits(limits=1):
        assert manifest["training"]==fit()[1]
        start=min(col(test,"origin"))
        assert start-fit()[1]["latest"]>=5*86400
        params=calibration(past,start)
        entry=manifest["groups"][group]
        assert entry["source"]==digest(ROOT/"2024"/(group+".csv"))
        base=col(test,"sgp4_frozen")
        predictions=dict(group=base*params["factor"],frozen=base,
            local_constant=np.full(len(test),params["constant"]),global_constant=col(test,"global_constant"),
            history=col(test,"history_radius"),bstar=col(test,"bstar_radius"))
        prev=radii(past)
        for name,x in radii(test).items():
            ratios=col(past,"sgp4")/prev[name]
            predictions[name]=x*multipliers(coords(past),ratios,coords(test))
            predictions[name+"_guard"]=predictions[name]*entry["rules"][name]["factor"]
        return predictions


if __name__=="__main__":
    if not __debug__: raise RuntimeError("Enable assertions")
    with threadpool_limits(limits=1):
        freeze()
