"""Experimental frozen low-perigee predictions, GCRS kilometres."""
import argparse,json
from research.storm_score import arc,issue,read,torch,reconstructed,Path,ARMS,H
from research.triad_prepare import build


def forecast(pairs,days):
    if not days or any(d not in H for d in days):
        raise ValueError("Use horizons of 1, 3, 7 or 30 days")
    if any(a[2:7]!=b[2:7] for a,b in pairs):
        raise ValueError("Mismatched identifiers")
    rec=arc(pairs,days)
    if not 155<=rec["per"]<300:
        raise ValueError("Expected mean perigee from 155 to below 300 km")
    init=reconstructed(rec)
    rows=[dict(r,h=int(d),pair=pairs[-1],init=init) for r,d in zip(build(rec),days,strict=True)]
    out=issue(rows,{"input":rec})
    return [{k:r[k] for k in ("h","sgp4",*ARMS)} for r in out]


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",type=Path)
    parser.add_argument("--days",type=int,nargs="+",default=list(H))
    args=parser.parse_args()
    torch.set_num_threads(1)
    print(json.dumps(dict(frame="GCRS",units="km",forecasts=forecast(read(args.history),args.days)),allow_nan=False))
