"""H22 forward-only historical quantile training and prediction."""
from unittest.mock import patch
from collections import Counter
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from research import calendar_data
from research.h22_audit import ROOT,signals,SOURCES,Path,read,load,verify,digest,seal,save_csv,col,h12
from research.h22_history import history,log

TRAIN=ROOT/"train"
DAYS=list(range(35,326,5))
MODES=("full","no_age","no_revision","no_history","base")


def generate(c):
    src=SOURCES[c]
    TRAIN.mkdir(exist_ok=True)
    with patch.object(h12,"OUT",src):
        tracks=h12.tracks(2024)
    weather=read(h12.CLEAN/"weather.json")
    members=load(src/"members.csv")
    for g in read(src/"selected.json")["groups"]:
        path=TRAIN/(g+".csv")
        receipt=path.with_suffix(".json")
        if receipt.exists():
            verify(receipt)
            continue
        batch=[]
        statuses=Counter()
        for m in members:
            if m["group"]!=g:
                continue
            k=m["id"]
            with patch.object(calendar_data,"DAYS",DAYS):
                raw=list(calendar_data.sample(2024,g,k,tracks[k],h12.utc(2024),weather))
            statuses.update(r["status"] for r in raw)
            rows=[r for r in raw if r["status"]=="ok"]
            for r,h in zip(rows,history(tracks[k],rows),strict=True):
                y=np.linalg.norm([r["base_"+a]-r["truth_"+a] for a in "xyz"])
                keys="ecc perigee altitude inclination bstar median_b drift_b mad_b age epoch".split()
                batch.append(dict(h,**{a:r[a] for a in keys},target=y))
        save_csv(path,batch)
        counts=TRAIN/(g+"-counts.csv")
        save_csv(counts,[dict(status=k,n=v) for k,v in sorted(statuses.items())])
        seal(receipt,{p.as_posix():digest(p) for p in (path,counts)})
        log(f"H22c 2024 {g} saved {len(batch)} labels.")


def design(rows,mode):
    if mode not in MODES:
        raise ValueError(mode)
    cols=[col(rows,k) for k in ("ecc","perigee","altitude","inclination","bstar")]
    if mode not in ("base","no_age"):
        cols.append(col(rows,"age"))
    if mode not in ("base","no_revision"):
        sig=signals([dict(r,hind_error=0,has_hind=0,age=0) for r in rows])
        cols.extend(sig[k] for k in ("revision","absolute","drift","dispersion"))
        cols.extend(col(rows,k) for k in ("rev28","span28","median_b"))
    if mode not in ("base","no_history"):
        for k in ("err7","err30","delta7","delta30"):
            v=col(rows,k)
            cols.append(v)
            if k.startswith("delta"):
                cols.append(abs(v))
    return np.column_stack(cols)


def fit():
    rows=[]
    for src in SOURCES.values():
        for g in read(src/"selected.json")["groups"]:
            verify(TRAIN/(g+".json"))
            rows.extend(load(TRAIN/(g+".csv")))
    latest=max(col(rows,"epoch"))
    assert latest<h12.utc(2025)-5*86400
    seal(TRAIN/"manifest.json",dict(n=len(rows),latest=latest,days=DAYS))
    models={}
    for mode in MODES:
        model=HistGradientBoostingRegressor(loss="quantile",quantile=.9,max_iter=140,
            learning_rate=.06,max_leaf_nodes=15,min_samples_leaf=80,l2_regularization=1.,
            early_stopping=False,random_state=42)
        models[mode]=model.fit(design(rows,mode),np.log1p(col(rows,"target")))
    return models,latest


def adjust(rows,models,bounded,fixed):
    out={}
    for mode,model in models.items():
        x=np.clip(np.expm1(model.predict(design(rows,mode))),1,15000)
        blend=np.sqrt(x*bounded)
        out["guard" if mode=="full" else mode]=np.clip(blend,bounded,2.25*bounded)
        if mode=="full":
            out["learned"]=x
            out["blend22"]=np.maximum(.95*fixed,blend)
    rev=signals(rows)["revision"]
    agreement=np.minimum(rev,np.nan_to_num(col(rows,"delta7"),nan=0.))
    out["shock"]=bounded*(1+np.clip((agreement-.15)*2.5,0,1)*np.exp(-col(rows,"age")/3))
    return out
