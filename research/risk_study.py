"""Retrospective ESA final-message classification. No orbital model predictions used."""
import csv
import json
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
import joblib
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.metrics import average_precision_score,confusion_matrix,fbeta_score,precision_recall_curve
from threadpoolctl import threadpool_limits
from debris.prepare import atomic
from debris.import_spacetrack import sha256
from research.catalogue_reference import save_csv
from debris.report import read

SOURCE=Path("data/raw/esa_train.csv")
OUT=Path("results/esa-risk-v1")
FIELDS="risk max_risk_estimate miss_distance relative_speed mahalanobis_distance t_sigma_r t_sigma_t t_sigma_n c_sigma_r c_sigma_t c_sigma_n t_obs_used c_obs_used".split()
NAMES=("latest","logistic","boosted")


def event(items):
    items=sorted((r for r in items if float(r["time_to_tca"])>=0),key=lambda r:float(r["time_to_tca"]))
    if not items or float(items[0]["time_to_tca"])>=1:
        return None
    past=[r for r in items if float(r["time_to_tca"])>=2]
    if not past:
        return None
    assert len({r["mission_id"] for r in items})==1
    latest=past[0]
    x=[float(latest[k]) if latest[k] else np.nan for k in FIELDS]
    x.extend([float(latest["time_to_tca"]),len(past),x[0]-float(past[-1]["risk"])])
    assert np.isfinite(x[0])
    return (latest["event_id"],latest["mission_id"],x,float(items[0]["risk"]))


def threshold(y,scores):
    p,r,t=precision_recall_curve(y,scores)
    value=5*p*r/np.maximum(4*p+r,1e-20)
    return float(t[np.argmax(value[:-1])])


def predict(name,x,y,test):
    if name=="latest":
        return test[:,0],None
    if name=="logistic":
        model=make_pipeline(SimpleImputer(strategy="median"),StandardScaler(),
            LogisticRegression(max_iter=1000,class_weight="balanced",random_state=42))
    else:
        model=HistGradientBoostingClassifier(max_iter=80,max_leaf_nodes=7,learning_rate=.05,
                    l2_regularization=1.,early_stopping=False,random_state=42)
    model.fit(x,y)
    return model.predict_proba(test)[:,1],model


def metrics(rows,name,decision):
    y=np.array([r["label"] for r in rows])
    s=[r[name] for r in rows]
    pred=[r[decision] for r in rows]
    tn,fp,fn,tp=confusion_matrix(y,pred,labels=[0,1]).ravel()
    return dict(model=name,rule=decision,n=len(y),positives=int(y.sum()),tp=int(tp),fp=int(fp),
                fn=int(fn),tn=int(tn),f2=fbeta_score(y,pred,beta=2),ap=average_precision_score(y,s))


def main():
    OUT.mkdir(exist_ok=True)
    cfg=dict(source=sha256(SOURCE),script=sha256(Path(__file__)),fields=FIELDS+["time","count","risk_change"])
    stamp=OUT/"manifest.json"
    if stamp.exists() and read(stamp)!=cfg:
        raise ValueError("Use a fresh output folder")
    atomic(stamp,cfg)
    groups=defaultdict(list)
    with SOURCE.open(newline="") as f:
        for r in csv.DictReader(f):
            groups[r["event_id"]].append({k:r[k] for k in [*FIELDS,"time_to_tca","event_id","mission_id"]})
    data=[a for rows in groups.values() if (a:=event(rows)) is not None]
    del groups
    ids,mission,x,final=map(np.asarray,zip(*data))
    x[~np.isfinite(x)]=np.nan
    y=(final>=-6).astype(int)
    assert np.isfinite(final).all() and len(set(ids))==len(ids)
    output=[]
    for fold,(train,test) in enumerate(GroupKFold(5).split(x,y,mission)):
        dest=OUT/f"fold-{fold}.json"
        assert set(mission[train]).isdisjoint(mission[test])
        if not dest.exists():
            result=[dict(id=str(ids[i]),mission=str(mission[i]),fold=fold,label=int(y[i]),
                     latest_rule=int(x[i,0]>=-6)) for i in test]
            for name in NAMES:
                scores=np.full(len(train),np.nan)
                for a,b in GroupKFold(4).split(x[train],y[train],mission[train]):
                    assert set(mission[train[a]]).isdisjoint(mission[train[b]])
                    scores[b]=predict(name,x[train[a]],y[train[a]],x[train[b]])[0]
                assert np.isfinite(scores).all()
                cutoff=threshold(y[train],scores)
                values,model=predict(name,x[train],y[train],x[test])
                if model is not None:
                    joblib.dump(model,OUT/f"{name}-{fold}.joblib")
                for row,s in zip(result,values):
                    row[name]=float(s)
                    row[name+"_cut"]=cutoff
                    row[name+"_flag"]=int(s>=cutoff)
            atomic(dest,result)
        records=read(dest)
        assert [r["id"] for r in records]==list(ids[test])
        output.extend(records)
        print(fold,len(output),flush=True)
    assert len({r["id"] for r in output})==len(data)
    save_csv(OUT/"predictions.csv",output)
    table=[metrics(output,"latest","latest_rule")]+[metrics(output,name,name+"_flag") for name in NAMES]
    save_csv(OUT/"summary.csv",table)
    splits=[]
    for i in range(5):
        part=[r for r in output if r["fold"]==i]
        for name in NAMES:
            splits.append(dict(fold=i,**metrics(part,name,name+"_flag")))
    save_csv(OUT/"by-fold.csv",splits)
    atomic(OUT/"complete.json",dict(events=len(data),positive=int(sum(y)),missions=len(set(mission))))
    print(table)


if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
