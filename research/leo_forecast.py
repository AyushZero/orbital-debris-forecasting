"""LEO-only entry point, with explicit osculating altitude checks before forecasting."""
from pathlib import Path
import argparse
import json
from research.aligned_forecast import forecast,read,np
from research.arc_motion import MU,R


def check_orbit(x):
    x=np.asarray(x,dtype=float)
    if x.ndim!=2 or x.shape[1]!=7 or not len(x) or not np.isfinite(x).all():
        raise ValueError("Expected finite GCRS positions and velocities in SI units")
    r,v=x[-1,1:4],x[-1,4:7]
    radius=np.linalg.norm(r)
    if radius<=R:
        raise ValueError("Invalid geocentric radius")
    h=np.cross(r,v)
    p=h@h/MU
    e=np.linalg.norm(np.cross(v,h)/MU-r/radius)
    if e>=1 or p/(1+e)<=R+120000 or p/(1-e)>R+4000000:
        raise ValueError("Outside solver domain. Require perigee above 120 km and apogee at most 4000 km.")


def predict(x,days):
    check_orbit(x)
    results=forecast(x,days)
    if any(r["tail"] is None for r in results):
        raise ValueError("Trajectory crossed the numerical altitude boundary")
    return results


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",type=Path)
    parser.add_argument("--days",nargs="+",type=float,default=[7.,30.])
    args=parser.parse_args()
    x=read(args.history)
    print(json.dumps(dict(origin=x[-1][0],days=args.days,frame="GCRS",units="km",
                          predictions=predict(x,args.days)),allow_nan=False))
