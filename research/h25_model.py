"""Nested training and source-year width constraints for H25."""
import sys
import joblib
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits
from research import h23_model as broad,h24_model as prior
from research.h23_split import TRAIN,EXTERNAL
from research.h25_features import ROOT,H23,OLD,Path,load,read,verify,digest,seal,save_csv,log,col,GROUPS,DAY,data,EXTRA
from research.h25_audit import SPLIT

MODES=("enhanced","phase","normalized")


def matrix(rows,mode):
    x=prior.matrix(rows,"enhanced")
    if mode=="enhanced":
        return x
    return np.column_stack([x,*[col(rows,k) for k in EXTRA]])


def anchor(rows,mode):
    if mode!="normalized":
        return np.ones(len(rows))
    return col(rows,"anchor")


def train(rows):
    models={}
    for mode in MODES:
        y=np.log1p(col(rows,"error"))-np.log(anchor(rows,mode))
        m=HistGradientBoostingRegressor(loss="quantile",quantile=.9,learning_rate=.06,max_iter=140,
            max_leaf_nodes=15,min_samples_leaf=35,l2_regularization=1.,early_stopping=False,random_state=42)
        models[mode]=m.fit(matrix(rows,mode),y)
    return models


def predict(rows,models):
    x={k:np.clip(np.expm1(m.predict(matrix(rows,k))+np.log(anchor(rows,k))),1,50000)
       for k,m in models.items()}
    x["joint"]=np.sqrt(x["enhanced"]*x["normalized"])
    return x


def calibrate(rows):
    groups=np.array([r["group"] for r in rows])
    def mean(x):
        return float(np.mean([x[groups==g].mean() for g in sorted(set(groups))]))
    def q(k):
        return prior.scale([dict(group=r["group"],ratio=float(r["error"])/float(r[k])) for r in rows])
    base=q("enhanced")
    ref=base*col(rows,"enhanced")
    budget=.95*mean(ref)
    factors=dict(h24=base,uniform=base*.95,calibrated=q("joint"))
    for k in ("phase","normalized","joint"):
        factors[k]=budget/mean(col(rows,k))
    if "broad" in rows[0]:
        factors["blend_budget"]=budget/mean(np.sqrt(ref*col(rows,"broad")))
    return dict(factors=factors,budget=budget,reference=mean(ref))


def apply(rows,models,params,old=None):
    assert not set(params["held"]).intersection(params["source"])
    assert set(r["group"] for r in rows)<=set(params["held"])
    assert min(col(rows,"origin"))-params["latest"]>=5*DAY
    x=predict(rows,models)
    f=params["factors"]
    out={k:f[k]*x[k] for k in ("phase","normalized","joint")}
    out.update(h24=f["h24"]*x["enhanced"],uniform=f["uniform"]*x["enhanced"],
               calibrated=f["calibrated"]*x["joint"])
    if old is not None:
        out["blend"]=np.sqrt(old*out["h24"])
        out["blend_budget"]=f["blend_budget"]*out["blend"]
    return out


def broad_rows():
    rows=[]
    for s in load(H23/"split.csv"):
        g=s["group"]
        path=(H23/"broad/train" if s["pool"] in EXTERNAL else TRAIN)/(g+".csv")
        verify(path.with_suffix(".json"))
        rows.extend(dict(r,pool=s["pool"]) for r in load(path) if int(r["day"])<=225)
    return rows


def freeze():
    verify(ROOT/"inputs.json")
    paths=[Path(__file__),ROOT/"inputs.json",H23/"broad/external/complete.json"]
    seal(ROOT/"model.json",{p.as_posix():digest(p) for p in paths})
    log("H25c.2 Frozen model and historical budget implementation. Run h25_model 2024 then 2022.")


def run(year):
    verify(ROOT/"model.json")
    verify(ROOT/"inputs.json")
    features={g:data(year,g) for g in GROUPS}
    population=broad_rows() if year==2024 else []
    for pool in prior.POOLS:
        folder=ROOT/"fit"/str(year)/pool
        folder.mkdir(exist_ok=True,parents=True)
        receipt=folder/"complete.json"
        if receipt.exists():
            verify(receipt)
            continue
        source=[g for g in GROUPS if SPLIT[g]!=pool]
        held=[g for g in GROUPS if SPLIT[g]==pool]
        rows=[r for g in source for r in features[g]]
        paths=[ROOT/"model.json",*[ROOT/str(year)/(g+".json") for g in source]]
        val=[]
        for inner in prior.POOLS:
            if inner==pool:
                continue
            p=folder/(inner+".csv")
            stamp=p.with_suffix(".json")
            if not stamp.exists():
                fit=[r for r in rows if SPLIT[r["group"]]!=inner and int(r["day"])<=225]
                q=[r for r in rows if SPLIT[r["group"]]==inner and int(r["day"])>=265]
                last=max(col(fit,"epoch"))
                assert min(col(q,"origin"))-last>=5*DAY
                assert {r["id"] for r in q}.isdisjoint(r["id"] for r in fit)
                x=predict(q,train(fit))
                if population:
                    early=[r for r in population if r["pool"] not in (pool,inner)]
                    assert not set(held).intersection(r["group"] for r in early)
                    assert {r["id"] for r in q}.isdisjoint(r["id"] for r in early)
                    last=max(last,max(col(early,"epoch")))
                    assert min(col(q,"origin"))-last>=5*DAY
                    x["broad"]=broad.radius(broad.fit(early),broad.design(q,"full"))
                save_csv(p,[dict(group=r["group"],day=r["day"],id=r["id"],error=r["error"],
                    origin=r["origin"],last=last,**{k:v[i] for k,v in x.items()}) for i,r in enumerate(q)])
                seal(stamp,{v.as_posix():digest(v) for v in [p,*paths]})
            verify(stamp)
            val.extend(load(p))
            paths.extend([p,stamp])
        params=dict(year=year,source=source,held=held,n=len(rows),latest=max(col(rows,"epoch")),**calibrate(val))
        prev=(read(OLD/pool/"train.json")["scale"] if year==2024 else
              read(OLD/"backtest/scores-2023"/pool/"sources.json")["factors"]["enhanced"])
        np.testing.assert_allclose(prev,params["factors"]["h24"],rtol=1e-11)
        seal(folder/"params.json",params)
        joblib.dump(train(rows),folder/"trees.joblib",compress=3)
        paths.extend([folder/"params.json",folder/"trees.joblib"])
        seal(receipt,{p.as_posix():digest(p) for p in paths})
        log(f"H25c {year} excluded {pool}. Source mean budget {params['budget']:.2f} km, H24 scale reproduced.")


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["freeze"],["2024"],["2022"]):
        raise ValueError("Use freeze, 2024 or 2022 with assertions")
    with threadpool_limits(limits=1):
        freeze() if sys.argv[1]=="freeze" else run(int(sys.argv[1]))
