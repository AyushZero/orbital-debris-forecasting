"""Separate 2018 history regressor, 2019 calibration, no test outcomes."""
from pathlib import Path
import numpy as np
import joblib
from sklearn.base import clone
from threadpoolctl import threadpool_limits
from research.calendar_data import OUT,load,read,seal,digest,DAY,save
from research.confirm_eval import OLD,BASE,matrix,col,FULL,threshold
from research.rolling_fit import TRUTH

CK=OUT/"historical.joblib"


def rows(year):
    folder=OUT/str(year)
    result={}
    for g,h in read(folder/"data.json")["groups"].items():
        path=folder/(g+".csv")
        assert digest(path)==h
        result[g]=load(path)
    return result


def raw(sample):
    return np.linalg.norm(matrix(sample,BASE)[:,:3]-matrix(sample,TRUTH),axis=1)


def valid(y):
    return [r for group in rows(y).values() for r in group if r["status"]=="ok"]


def scale(net,sample):
    return np.maximum(1.,np.expm1(net.predict(matrix(sample,FULL))))


def main():
    assert read(OUT/"prepared.json")["coverage"]==digest(OUT/"coverage.csv")
    source=OLD/"audit/history_scale.joblib"
    paths=[source,Path(__file__),Path("CALENDAR_PROTOCOL.md"),*[OUT/str(y)/"data.json" for y in (2018,2019)]]
    seal(OUT/"fit-inputs.json",{p.as_posix():digest(p) for p in paths})
    train,cal=valid(2018),valid(2019)
    assert max(col(train,"epoch"))+5*DAY<=min(col(cal,"origin"))
    if not CK.exists():
        model=clone(joblib.load(source))
        model.fit(matrix(train,FULL),np.log1p(raw(train)))
        joblib.dump(model,CK.with_suffix(".tmp"))
        CK.with_suffix(".tmp").replace(CK)
    net=joblib.load(CK)
    y=raw(cal)
    x=scale(net,cal)
    factor=threshold(y/x)
    save(OUT/"calibration.csv",[dict(event=r["event"],id=r["id"],day=r["day"],epoch=r["epoch"],
                error=e,scale=s) for r,e,s in zip(cal,y,x)])
    meta=dict(fit=len(train),cal=len(cal),last_label=max(col(cal,"epoch")),constant=threshold(y),factor=factor,
              model=digest(CK),table=digest(OUT/"calibration.csv"))
    seal(OUT/"fit.json",meta)
    print(meta)


if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
