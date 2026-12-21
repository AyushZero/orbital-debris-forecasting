"""Local comparison in GCRS km from 7-14 days of chronological TLE pairs."""
import argparse,json
from research.triad_fit import ROOT,read,torch,np,Satrec,DAY,reconstructed,build,Path
from research.triad_periodic import candidates
from research.triad_prepare import observed
from research.triad_survival import prefix,logits,nn


def arc(pairs,days):
    sats=[Satrec.twoline2rv(*pair) for pair in pairs]
    if len(sats)<3 or len({s.satnum for s in sats})!=1:
        raise ValueError("Need at least three observations of one object")
    t=np.array([observed(s)[0] for s in sats])
    if not (np.all(np.diff(t)>0) and 7<=np.ptp(t)/DAY<=14):
        raise ValueError("Need a sorted history spanning 7 to 14 days")
    if not days or not all(0<d<=31 for d in days):
        raise ValueError("Expected positive horizons up to 31 days")
    s=sats[-1]
    return dict(uid="input",id=str(s.satnum),year=2000,day=0.,event="input",split="inference",
                per=s.a*s.radiusearthkm*(1-s.ecco)-s.radiusearthkm,tle=pairs,
                targets={str(i):d for i,d in enumerate(days)})


@torch.no_grad()
def forecast(pairs,days,include_extended=False):
    rec=arc(pairs,days)
    init=reconstructed(rec)
    rows=[dict(r,init=init) for r in build(rec)]
    out=candidates(rows,{"input":rec})
    net=nn.Sequential(nn.Linear(8,16),nn.Tanh(),nn.Linear(16,2)).double()
    net.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in read(ROOT/"survival-net.json").items()})
    x,prior=prefix(rec)
    prob=logits(net,[dict(x=x,prior=prior,h=h) for h in days]).sigmoid().tolist()
    methods=["independent","periodic","numerical","sgp4","hybrid","blend"]
    if include_extended:
        from research.triad_extend import updated
        methods.append("extended")
        if all(r["sgp4"] is None for r in rows):
            extended=[None]*len(rows)
        else:
            extended=updated(rows)
        for r,p in zip(out,extended):
            r["extended"]=p
    return [dict(days=d,decay_probability_estimate=q,**{m:r[m] for m in methods})
            for r,d,q in zip(out,days,prob)]


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",type=Path)
    parser.add_argument("--days",type=float,nargs="+",default=[1.,3.,7.,30.])
    parser.add_argument("--extended",action="store_true",help="Also compare the low-perigee refit")
    args=parser.parse_args()
    torch.set_num_threads(1)
    print(json.dumps(dict(frame="GCRS",units="km",forecasts=forecast(read(args.history),args.days,args.extended)),allow_nan=False))
