"""Post hoc 30-day check. Constrain ML to interpolate recent orbital forecasts."""
import csv
from pathlib import Path
import numpy as np
from astropy.time import Time
import joblib
from sgp4.api import Satrec
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits
from debris.run import FOLDS, fingerprint
from debris.prepare import RAW,CLEAN,utc,atomic
from debris.report import read
from research.phase_ml import matrix,rotate,angle,EVENTS,CAP
from research.sgp4_states import ROOT
from research.catalogue_reference import save_csv

DEST=ROOT/"pool30"
COLS="valid spread shift age_days outlier relative_mad ecc altitude".split()


def records(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def recover(rows):
    wanted={}
    for r in rows:
        t=float(r["origin"])
        x=np.load(CLEAN/(r["id"]+".npy"))
        i=np.searchsorted(x[:,0],t)
        assert x[i,0]==t
        wanted[r["id"]]=dict.fromkeys(x[max(0,i-6):i+1,0])
    for path in sorted(RAW.glob("gp-annual-*.csv")):
        with path.open(encoding="utf-8-sig",newline="") as f:
            for row in csv.DictReader(f):
                key=row["NORAD_CAT_ID"]
                if key in wanted:
                    t=utc(row["EPOCH"])
                    if t in wanted[key] and wanted[key][t] is None:
                        sat=Satrec.twoline2rv(row["TLE_LINE1"],row["TLE_LINE2"])
                        assert sat.satnum==int(key)
                        wanted[key][t]=sat
    return wanted


def pool(row,sats,jd,frac):
    assert max(sats)==float(row["origin"]) and all(sats.values())
    states=[]
    for s in sats.values():
        status,p,v=s.sgp4(jd,frac)
        states.append(None if status or not 120<=np.linalg.norm(p)-6378.137<=2100
                      else [*p,*v])
    valid=[s for s in states if s is not None]
    shift=spread=0.
    if states[-1] is not None and len(valid)>=3:
        # Same epoch and frame for every candidate. Signed angle relative to latest TLE.
        angles=angle(np.tile(states[-1],(len(valid),1)),np.array(valid)[:,:3])
        shift=float(np.clip(np.median(angles),-CAP,CAP))
        spread=np.median(abs(angles-np.median(angles)))
    med,mad,b=(float(row[k]) for k in ("median_b","mad_b","bstar"))
    return dict(id=row["id"],valid=len(valid),candidates=len(states),spread=spread,shift=shift,
                age_days=(max(sats)-min(sats))/86400,outlier=(b-med)/(mad+1e-6),
                relative_mad=mad/(abs(med)+1e-6),ecc=row["ecc"],altitude=row["altitude"])


def main():
    DEST.mkdir(exist_ok=True)
    src=ROOT/"states-30.csv"
    stamp=DEST/"manifest.json"
    cfg=dict(hash=fingerprint([Path(__file__),Path("research/phase_ml.py"),src,
              *sorted(RAW.glob("gp-annual-*.csv")),*sorted(CLEAN.glob("*.npy"))]))
    if stamp.exists() and read(stamp)!=cfg:
        raise ValueError("Inputs changed")
    atomic(stamp,cfg)
    rows=records(src)
    cache=DEST/"pool.csv"
    if not cache.exists():
        sats=recover(rows)
        times=Time([float(r["epoch"]) for r in rows],format="unix")
        save_csv(cache,[pool(r,sats[r["id"]],jd,frac) for r,jd,frac in zip(rows,times.jd1,times.jd2)])
    features=records(cache)
    assert [r["id"] for r in rows]==[r["id"] for r in features]
    x=matrix(features,COLS)
    shift=matrix(features,["shift"]).ravel()
    states=matrix(rows,["base_"+k for k in "xyzuvw"])
    truth=matrix(rows,["truth_"+k for k in "xyz"])
    y=angle(states,truth)
    report=[]
    with threadpool_limits(limits=1):
        for event in EVENTS:
            test=np.array([r["cloud"] in FOLDS[event] for r in rows])
            train=(~test)&(abs(shift)>1e-8)
            model=HistGradientBoostingRegressor(loss="absolute_error",learning_rate=.05,max_iter=80,
               max_leaf_nodes=7,min_samples_leaf=40,l2_regularization=1.,early_stopping=False,random_state=42)
            model.fit(x[train],np.clip(y[train]/shift[train],0,1))
            joblib.dump(model,DEST/(event+".joblib"))
            w=np.clip(model.predict(x[test]),0,1)
            out=[dict(id=rows[i]["id"],epoch=rows[i]["epoch"],weight=a,shift=shift[i])
                 for i,a in zip(np.flatnonzero(test),w)]
            base=np.linalg.norm(states[test,:3]-truth[test],axis=1)
            for name,fraction in (("base",0),("median",1),("half",.5),("learned",w)):
                p=rotate(states[test],shift[test]*fraction)
                err=np.linalg.norm(p-truth[test],axis=1)
                for row,value in zip(out,err):
                    row[name+"_km"]=value
                report.append(dict(event=event,model=name,train=int(train.sum()),n=len(err),
                   median_km=np.median(err),p90_km=np.quantile(err,.9),delta=np.median(err-base),
                   wins=int(sum(err<base)),ties=int(sum(err==base)),worse_over_100km=int(sum(err-base>100))))
            save_csv(DEST/(event+".csv"),out)
            save_csv(DEST/"summary.csv",report)


if __name__=="__main__":
    main()
