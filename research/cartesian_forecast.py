"""Freeze two independent variants and density sensitivities before label access."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from research.cartesian_ode import (ROOT,OLD,read,lock,torch,np,DAY,nets,enrich,encode,setup,xyz,
                load_model,positions,profile)
from research.dynamic_history import forcing
from research.dynamic_gravity import aligned
from research.full_train import digest
from research.leo_forecast import check_orbit


def simulate(raw):
    base=encode(raw)
    r=enrich(base)
    prev=positions([base],prior())[0]
    candidate=positions([r],nets())[0]
    args=setup(r)
    d=r["days"]
    pos=xyz(args,d)
    # ± one historical log-density SD, no forecast-weather observations.
    k,_=forcing(r)
    sigma=np.clip(np.std(np.log(k)),.05,.7)
    stress=[xyz(args,d,np.exp(sign*sigma)) for sign in (-1.,1.)]
    return dict(candidate=candidate.tolist(),previous=prev.tolist(),
                cartesian=None if pos is None else pos.tolist(),
                log_density_sigma=float(sigma),
                sensitivity_km=[None if pos is None or z is None else float(np.linalg.norm(z-pos)) for z in stress])


from functools import lru_cache
@lru_cache(None)
def prior():
    return load_model()


def forecast(x,days):
    x=np.asarray(x,dtype=float)
    check_orbit(x)
    if len(x)<3 or np.any(np.diff(x[:,0])<=0) or not 7<=np.ptp(x[:,0])/DAY<=14 or not days or not all(0<d<=31 for d in days):
        raise ValueError("Use 7-14 days of sorted observations and forecast horizons up to 31 days")
    hist,states=aligned(x,days)
    results=[]
    for d,(p,u) in zip(days,states):
        if p is None:
            raise ValueError("Outside solver domain")
        results.append(dict(days=d,**simulate(dict(**hist,days=d,p=p,u=u))))
    return results


def issue(r):
    return dict(id=r["id"],year=r["year"],cloud=r["cloud"],h=r["h"],per=r["per"],
                sgp4=r["sgp4"],**simulate(r))


if __name__=="__main__":
    import argparse,json
    parser=argparse.ArgumentParser()
    parser.add_argument("history",type=Path,nargs="?")
    parser.add_argument("--days",type=float,nargs="+",default=[7.,30.])
    parser.add_argument("--issue",action="store_true")
    args=parser.parse_args()
    torch.set_num_threads(1)
    if args.issue:
        files=[ROOT/"external.json",ROOT/"weights.json",OLD/"full.json",Path(__file__),
               *[Path("research")/("cartesian_"+name+".py") for name in ("fit","ode","prepare","inventory")]]
        lock(ROOT/"freeze.json",dict(primary="candidate (phase)",secondary="cartesian",files={str(f):digest(f) for f in files}))
        records=read(ROOT/"external.json")
        assert len(records)==len({(r["id"],r["h"]) for r in records})
        assert not {r["cloud"] for r in records}&{r["cloud"] for r in read(ROOT/"train.json")}
        # Materialize weather inputs in the parent before workers share them.
        for day in {int(r["origin"]//DAY) for r in records}:
            for j in range(1,16):
                profile(day-j)
        with ProcessPoolExecutor(4) as pool:
            out=[]
            for i,r in enumerate(pool.map(issue,records,chunksize=3),1):
                out.append(r)
                if i%100==0:
                    print(i,flush=True)
        lock(ROOT/"issued.json",out)
    elif args.history:
        print(json.dumps(dict(frame="GCRS",unit="km",forecasts=forecast(read(args.history),args.days)),allow_nan=False))
    else:
        parser.error("Supply a history file or --issue")
