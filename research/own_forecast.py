"""Forecast from a JSON array of [UTC Unix seconds, GCRS x,y,z metres, vx,vy,vz m/s]."""
import argparse
import json
from pathlib import Path
import numpy as np
import torch
from research.orbit_transfer import independent,base,o,fit,historical,DAY,OUT,read,load_models,infer
from research.free_orbit import history_features, elements
from research.orbit_gravity import state,propagate


def zonal(x,days,refit=False):
    if (len(x)<3 or not np.isfinite(x).all() or np.any(np.diff(x[:,0])<=0)
            or not 7<=np.ptp(x[:,0])/DAY<=14 or not days or not all(0<d<=31 for d in days)
            or days!=sorted(set(days))):
        raise ValueError("Expected 7-14 days of observations and increasing horizons up to 31 days")
    folder = OUT/"zonal"/"refit" if refit else OUT/"fits"
    models = load_models(read(folder/"own.json"))
    net,weather = base.setup()
    status,_,area,b = fit(x,x[:,0]-x[0,0],o.inputs(net,historical(x,weather)))
    env = o.inputs(net,o.context(weather,x[-1],31*DAY,"persistence"))[0]
    f,_ = history_features(x,[b[0],b[1],area],status)
    y = elements(torch.tensor(x[-1,1:7])).numpy()
    y[0] += b[1]
    y[5] += b[0]/np.linalg.norm(x[-1,1:4])
    rows = []
    for d in days:
        try:
            z = state(propagate(y,d*DAY,float(area),env))/1000
            p = z[:3]
            axis = np.cross(p,z[3:])
            u = np.cross(axis/np.linalg.norm(axis),p)
            row = dict(features=f,days=d,p=p.tolist(),u=u.tolist(),zero=0.,med=0.)
            rows.append(dict(coupled=p.tolist(),own=infer(models,"own",[row])[0].tolist(),status=status))
        except ArithmeticError:
            rows.append(dict(coupled=None,own=None,status="domain"))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",type=Path,help="7 to 14 days covered by local space weather")
    parser.add_argument("--days",nargs="+",type=float,default=[7.,30.])
    parser.add_argument("--model",choices=["original","zonal","refit"],default="original")
    args = parser.parse_args()
    x = np.array(json.loads(args.history.read_text(encoding="utf-8-sig")),dtype=float)
    if x.ndim!=2 or x.shape[1]!=7:
        parser.error("Each observation needs seven fields")
    predictions = independent(x,args.days) if args.model=="original" else zonal(x,args.days,args.model=="refit")
    print(json.dumps(dict(origin=x[-1,0],model=args.model,frame="GCRS",units="km",
          forecasts=[dict(days=d,**p) for d,p in zip(args.days,predictions)]),allow_nan=False))


if __name__=="__main__":
    main()
