"""Independent forecast with a time-varying effective inverse ballistic coefficient."""
import argparse
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from research.dynamic_gravity import aligned
from research.dynamic_history import encode,DAY
from research.dynamic_fit import ROOT,read,lock,positions,load_model,torch,np,digest,pack
from research.leo_forecast import check_orbit


def geometry(x,days):
    x=np.asarray(x,dtype=float)
    check_orbit(x)
    if (len(x)<3 or np.any(np.diff(x[:,0])<=0) or not 7<=np.ptp(x[:,0])/DAY<=14
            or not days or not all(0<d<=31 for d in days)):
        raise ValueError("Expected sorted GCRS history spanning 7-14 days and horizons up to 31 days")
    hist,states=aligned(x,days)
    return [dict(**hist,p=p,u=u,days=d) for d,(p,u) in zip(days,states)]


def forecast(x,days):
    rows=[encode(r) for r in geometry(x,days)]
    if any(r["p"] is None for r in rows):
        raise ValueError("Forecast outside the orbital solver domain")
    nets=load_model()
    pos=positions(rows,nets)
    X,d,b=pack(rows,False)[:3]
    with torch.no_grad():
        params=torch.stack([n.head(X).tanh() for n in nets])
        logratio=params[:,:,1]-params[:,:,2]*torch.expm1(-d/3)-params[:,:,3]*torch.expm1(-d/20)
        logratio+=.2*params[:,:,1]
        ratio=logratio.exp().mean(0).numpy()
    return [dict(days=day,position_km=y.tolist(),effective_cd_area_mass_m2_kg=float(r["inv"]*scale))
            for day,y,r,scale in zip(days,pos,rows,ratio)]


def one(record):
    from research.orbit_transfer import Satrec,observed,transform
    x=transform([observed(Satrec.twoline2rv(*s)) for s in record["tle"]])[:,:7]
    hs=sorted(record["epochs"],key=int)
    days=[(record["epochs"][h]-record["origin"])/DAY for h in hs]
    return [dict(r,id=record["id"],cloud=record["cloud"],h=int(h)) for h,r in zip(hs,geometry(x,days))]


def issue():
    paths=[ROOT/f for f in ("inputs-2025.json","labels.json","full.json","early.json","states-2025.json")]
    paths+=[Path("data/raw/EGM96.gfc"),*sorted(Path("research").glob("dynamic_*.py"))]
    lock(ROOT/"protocol.json",dict(primary="full J5-J8 plus MSIS 2.0",horizons=[7,30],
            files={str(p):digest(p) for p in paths}))
    with ProcessPoolExecutor(4) as pool:
        rows=[r for batch in pool.map(one,read(ROOT/"inputs-2025.json")) for r in batch]
    base=read(ROOT/"external.json")
    assert len(rows)==len(base)==220
    assert all((r["id"],r["h"])==(b["id"],b["h"]) for r,b in zip(rows,base))
    encoded=[encode(r) for r in rows if r["p"] is not None]
    full=load_model()
    y=positions(encoded,full)
    diff=np.linalg.norm(y-positions(encoded,load_model(order=32)),axis=1)
    print("quadrature km",np.median(diff),np.max(diff))
    output=iter(y)
    estimates=[]
    for r,b,j4,early in zip(rows,base,positions(base,full),positions(base,load_model("early"))):
        estimates.append(dict(id=r["id"],cloud=r["cloud"],h=r["h"],sgp4=b["sgp4"],
             primary=next(output).tolist() if r["p"] is not None else None,j4=j4.tolist(),early=early.tolist()))
    lock(ROOT/"predictions.json",estimates)
    print(len(estimates))


if __name__=="__main__":
    torch.set_num_threads(1)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",nargs="?",type=Path)
    parser.add_argument("--days",nargs="+",type=float,default=[7.,30.])
    parser.add_argument("--issue",action="store_true")
    args=parser.parse_args()
    if args.issue:
        issue()
    elif args.history:
        x=read(args.history)
        print(json.dumps(dict(origin=x[-1][0],frame="GCRS",forecasts=forecast(x,args.days)),allow_nan=False))
    else:
        parser.error("Provide a Cartesian history or --issue")
