"""Experimental GCRS positions in km and date-based reentry probabilities."""
import argparse,json
from research.delft_score import arc,issue,read,torch,np,reconstructed,Path,context
from research.triad_prepare import build


def forecast(pairs,days):
    rec=arc(pairs,days)
    if any(a[2:7]!=b[2:7] for a,b in pairs):
        raise ValueError("Mismatched identifiers")
    if not 155<=rec["per"]<300:
        raise ValueError("Expected mean perigee from 155 to below 300 km")
    init=reconstructed(rec)
    rows=[dict(r,pair=pairs[-1],init=init) for r in build(rec)]
    out=issue(rows,{"input":rec})
    tau,width=context(rec)[-2:]
    return [dict(days=d,decay_probability=1/(1+np.exp((tau-np.log(d))/width)),
                 **{k:r[k] for k in ("sgp4","hybrid","independent","numerical","choice","adaptive")})
            for r,d in zip(out,days,strict=True)]


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",type=Path)
    parser.add_argument("--days",type=float,nargs="+",default=[1.,3.,7.,30.])
    args=parser.parse_args()
    torch.set_num_threads(1)
    print(json.dumps(dict(frame="GCRS",units="km",forecasts=forecast(read(args.history),args.days)),allow_nan=False))
