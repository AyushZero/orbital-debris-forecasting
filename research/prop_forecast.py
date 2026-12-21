"""Experimental below-300 km forecasts from chronological TLE pairs. Positions are GCRS km."""
import argparse,json
from research.prop_fit import ROOT,read,torch,Satrec,np,Path,estimate,lock
from research.prop_epoch import estimate as physical
from research.triad_forecast import arc
from research.triad_fit import build,reconstructed
from research.prop_dsgp import benchmark


def forecast(pairs,days,include_esa=False):
    rec=arc(pairs,days)
    if not 155<=rec["per"]<300:
        raise ValueError("This experiment covers TLE mean perigee from 155 to below 300 km")
    if any(s[0][2:7]!=s[1][2:7] for s in pairs):
        raise ValueError("Mismatched catalogue identifiers")
    init=reconstructed(rec)
    rows=[dict(r,pair=pairs[-1],init=init) for r in build(rec)]
    # dSGP4 squeezes singleton batches. Keep two samples even for a single valid horizon.
    batch=rows+rows
    out=[dict(days=d,sgp4=r["sgp4"]) for r,d in zip(rows,days)]
    for name in ("independent","numerical","hybrid"):
        predictions=(estimate if name=="hybrid" else physical)(batch,name)
        for r,p in zip(out,predictions):
            r[name]=p
    if include_esa:
        raw,esa=benchmark(batch)
        for r,p,q in zip(out,raw,esa):
            r["dsgp4"]=p if r["sgp4"] is not None else None
            r["esa"]=q if r["sgp4"] is not None else None
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",type=Path)
    parser.add_argument("--days",type=float,nargs="+",default=[1.,3.,7.,30.])
    parser.add_argument("--esa",action="store_true")
    args=parser.parse_args()
    torch.set_num_threads(1)
    print(json.dumps(dict(frame="GCRS",units="km",forecasts=forecast(read(args.history),args.days,args.esa)),allow_nan=False))
