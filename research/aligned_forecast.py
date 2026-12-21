"""Frozen independent forecasts using the aligned, tail-sensitive ensemble."""
import argparse
import json
from pathlib import Path
from research.aligned_fit import np,torch,features,models,shift,read,CLEAN,DEST
from research.arc_axis import aligned
from research.arc_robust import load
from research.arc_motion import DAY


def forecast(x,days,compare=False):
    x=np.asarray(x,dtype=float)
    if (x.ndim!=2 or x.shape[1]!=7 or len(x)<3 or not np.isfinite(x).all()
            or np.any(np.diff(x[:,0])<=0) or not 7<=np.ptp(x[:,0])/DAY<=14
            or not days or not all(0<d<=31 for d in days)):
        raise ValueError("Use 7-14 days of sorted GCRS history and horizons up to 31 days")
    hist,states=aligned(x,days)
    if hist["status"]!="ok":
        return [dict(tail=None,old=None) for d in days]
    r=features(hist,read(CLEAN/"weather.json"))
    X,d,v,a=[torch.tensor(z,dtype=torch.double) for z in ([r["x"]],days,[r["v"]],[r["a"]])]
    shifts={"tail":shift(models("tail"),X,d,v,a).numpy()}
    if compare:
        shifts["old"]=shift(load("rolling"),X[:,:22],d,v,a).numpy()
    out=[]
    for i,(p,u) in enumerate(states):
        row={}
        for k,s in shifts.items():
            if p is None:
                row[k]=None
                continue
            angle=s[i]/np.linalg.norm(p)
            row[k]=(np.array(p)*np.cos(angle)+np.array(u)*np.sin(angle)).tolist()
        out.append(row)
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",type=Path)
    parser.add_argument("--days",nargs="+",type=float,default=[7.,30.])
    args=parser.parse_args()
    hist=read(args.history)
    print(json.dumps(dict(origin=hist[-1][0],frame="GCRS",unit="km",days=args.days,
                          forecasts=forecast(hist,args.days)),allow_nan=False))
