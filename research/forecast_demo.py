"""Historical 30-day project demonstration without reading target observations."""
import argparse
import json
import numpy as np
import joblib
from threadpoolctl import threadpool_limits
from astropy.time import Time
from debris.prepare import CLEAN,DAY,transform,atomic
from debris.report import read
from debris.run import prefix,FOLDS
from research.sgp4_comparator import source_tle
from research.sgp4_states import ROOT,features
from research.phase_ml import rotate,FULL,matrix,CAP,EVENTS
from research.event_adaptation import DEST


def forecast(key,days=30.,cut=90):
    if not 29<=days<=31 or cut not in (60,90,120):
        raise ValueError("Choose 29–31 days and a fitted adaptation cutoff")
    index=read(CLEAN/"index.json")
    if key not in index:
        raise ValueError("Choose an ID in the imported catalogue")
    event,=[f for f in EVENTS if index[key] in FOLDS[f]]
    folder=DEST/f"{cut}-{event}"
    split=read(folder/"split.json")
    # Stop at the first epoch outside the allowed prefix. Do not load target coordinates.
    track=np.load(CLEAN/f"{key}.npy",mmap_mode="r")
    n=0
    while n<len(track) and track[n,0]<=track[0,0]+14*DAY:
        n+=1
    x=track[:n].copy()
    if prefix(x) is None:
        raise ValueError("Insufficient prefix")
    origin=x[-1,0]
    if origin<split["cutoff"] or key in split["train"]:
        raise ValueError("Local model unavailable at this origin or fragment used for training")
    sat=source_tle(key,origin)
    inputs=features(x,sat,read(CLEAN/"weather.json"))
    epoch=origin+days*DAY
    t=Time(epoch,format="unix",scale="utc")
    status,r,v=sat.sgp4(t.jd1,t.jd2)
    if status:
        raise ValueError(f"SGP4 failed with status {status}")
    state=transform([(epoch,*r,*v,sat.bstar)])[:,1:7]/1000
    with threadpool_limits(limits=1):
        d=joblib.load(folder/"history.joblib").predict(matrix([inputs],FULL))
    corrected=rotate(state,d)[0]
    return dict(id=key,event=event,cutoff_day=cut,prefix_count=n,origin_unix=origin,
                forecast_unix=epoch,forecast_utc=t.utc.isot,frame="GCRS",units="km",
                sgp4=state[0,:3].tolist(),phase_rad=float(np.clip(d[0],-CAP,CAP)),
                corrected=corrected.tolist(),shift_km=float(np.linalg.norm(corrected-state[0,:3])),
                note="Retrospective research forecast. A shift is not an accuracy gain.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id",nargs="?",default="51512")
    parser.add_argument("--days",type=float,default=30.)
    parser.add_argument("--cut",type=int,choices=(60,90,120),default=90)
    args=parser.parse_args()
    result=forecast(args.id,args.days,args.cut)
    folder=ROOT/"demo"
    folder.mkdir(exist_ok=True)
    atomic(folder/f"{args.id}-{args.days}-{args.cut}.json",result)
    print(json.dumps(result,indent=2))
