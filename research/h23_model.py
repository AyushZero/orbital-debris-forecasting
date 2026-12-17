"""Source-only fitting, calibration and radius policies for H23."""
from collections import defaultdict
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from research.h22_model import design,signals,col,TRAIN,load


def spread(rows):
    rng=np.random.default_rng(23)
    groups=defaultdict(lambda:defaultdict(list))
    for i,r in enumerate(rows):
        groups[r["group"]][int(r["day"])].append(i)
    selected=[]
    for dates in groups.values():
        remaining=sum(len(v) for d,v in dates.items() if d%40==0)
        for v in dates.values():
            rng.shuffle(v)
        while remaining:
            for d in rng.permutation(sorted(dates)):
                if remaining and dates[d]:
                    selected.append(dates[d].pop())
                    remaining-=1
    return sorted(selected)


def weights(rows):
    _,idx,n=np.unique(col(rows,"day"),return_counts=True,return_inverse=True)
    return len(rows)/(len(n)*n[idx])


def fit(rows,mode="full",balanced=False):
    reg=HistGradientBoostingRegressor(loss="quantile",quantile=.9,max_iter=140,
            learning_rate=.06,max_leaf_nodes=15,min_samples_leaf=80,l2_regularization=1.,
            early_stopping=False,random_state=42)
    return reg.fit(design(rows,mode),np.log1p(col(rows,"target")),
                   sample_weight=weights(rows) if balanced else None)


def radius(model,x):
    return np.clip(np.expm1(model.predict(x)),1,15000)


def train(split,fold):
    source=[s["group"] for s in split if s["fold"] not in (fold,"external")]
    rows=[r for g in source for r in load(TRAIN/(g+".csv"))]
    early=[r for r in rows if int(r["day"])<=225]
    cal=[r for r in rows if int(r["day"])>=265]
    gap=(min(col(cal,"origin"))-max(col(early,"epoch")))/86400
    assert gap>=5
    def size(mode):
        x=radius(fit(early,mode),design(cal,mode))
        return np.mean([x[[r["group"]==g for r in cal]].mean() for g in source])
    factor=size("full")/size("base")
    assert np.isfinite(factor) and factor>0
    sparse=[r for r in rows if int(r["day"])%40==0]
    wide=[rows[i] for i in spread(rows)]
    assert len(sparse)==len(wide)
    models=dict(full=fit(rows),simple=fit(rows,"base"),sparse=fit(sparse),
                spread=fit(wide),balanced=fit(rows,balanced=True))
    return models,dict(source=source,n=len(rows),sparse=len(sparse),early=len(early),cal=len(cal),
                       gap=gap,factor=factor,latest=max(col(rows,"epoch")))


def policies(x,m,revision,delta):
    protect=(revision>.25)&(delta>.25)
    lower=np.where(protect,x,.90*x)
    return dict(matched=m,uniform=.95*x,pool=np.clip(.95*np.sqrt(x*m),lower,1.25*x),
                selective=np.where(protect,x,np.clip(np.sqrt(x*m),.88*x,x)))


def predict(rows,models,info):
    assert min(col(rows,"origin"))-info["latest"]>=5*86400
    x=design(rows,"full")
    out={k:radius(v,design(rows,"base") if k=="simple" else x) for k,v in models.items()}
    out.update(policies(out["full"],out["simple"]*info["factor"],
                        signals(rows)["revision"],col(rows,"delta7")))
    return out
