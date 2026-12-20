"""GCRS forecasts in km from historical Unix seconds, metres, metres/second."""
import argparse
import json
from pathlib import Path
from research.arc_robust import np,torch,read,CLEAN,DAY,arc,encode,screen,load,shift


def forecast(x,days,mode):
    x = np.asarray(x,dtype=float)
    if (x.ndim!=2 or x.shape[1]!=7 or len(x)<3 or not np.isfinite(x).all()
            or np.any(np.diff(x[:,0])<=0) or not 7<=np.ptp(x[:,0])/DAY<=14
            or not days or not all(0<d<=31 for d in days)):
        raise ValueError("Use a 7-14 day GCRS history and horizons up to 31 days")
    if mode=="aligned":
        from research.arc_axis import aligned
        hist,states = aligned(x,days)
    else:
        hist,states = arc(x,days)
    if hist["status"]!="ok" or any(p is None for p,u in states):
        hist,states = arc(x,days,True)
    if hist["status"]!="ok":
        raise ValueError("History outside numerical domain")
    r = encode(screen(hist),read(CLEAN/"weather.json"))
    args = [torch.tensor(v,dtype=torch.double) for v in ([r["x"]],days,[r["v"]],[r["a"]])]
    shifts = shift(load("rolling" if mode=="aligned" else mode),*args).numpy()
    output = []
    for (p,u),s,d in zip(states,shifts,days):
        position = None
        if p is not None:
            angle = s/np.linalg.norm(p)
            position = (np.asarray(p)*np.cos(angle)+np.asarray(u)*np.sin(angle)).tolist()
        output.append(dict(days=d,km=position))
    return dict(origin=x[-1,0],frame="GCRS",model=mode,used=len(r["t"]),forecasts=output)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",type=Path)
    parser.add_argument("--days",nargs="+",type=float,default=[7.,30.])
    parser.add_argument("--model",choices=["rolling","long","aligned"],default="aligned")
    args = parser.parse_args()
    print(json.dumps(forecast(json.loads(args.history.read_text(encoding="utf-8-sig")),
                              args.days,args.model),allow_nan=False))
