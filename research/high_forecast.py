"""Run the high-perigee energy model on GCRS histories (Unix seconds, m, m/s)."""
import json
import argparse
from pathlib import Path
from research.high_fit import load,positions,torch,np,read
from research.high_energy import attach,encode
from research.dynamic_forecast import geometry


def forecast(x,days):
    x=np.asarray(x,dtype=float)
    rows=geometry(x,days)
    if any(r["p"] is None for r in rows):
        raise ValueError("Orbit leaves the numerical domain")
    y=rows[0]["y"]
    per=y[0]/(1+np.hypot(y[1],y[2]))/1000-6378.137
    if per<650:
        raise ValueError("Below the high-altitude training range")
    result=positions([attach(encode(r),x) for r in rows],load())
    return [dict(days=d,position_km=p.tolist()) for d,p in zip(days,result)]


if __name__=="__main__":
    torch.set_num_threads(1)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",type=Path)
    parser.add_argument("--days",nargs="+",type=float,default=[7.,30.])
    args=parser.parse_args()
    print(json.dumps(dict(frame="GCRS",forecasts=forecast(read(args.history),args.days)),allow_nan=False))
