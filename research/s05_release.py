"""Controlled noisy inverse problem with uncertain release epoch."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import least_squares
from debris.prepare import CLEAN, DATES, DAY, utc, atomic
from research.simulator import Hybrid, atmosphere, initial, breakup, trajectory, TIMES, propagate
from research.s04g_state import receipt, read, save_csv

ROOT = Path("results/s05-v1")
HOURLY = np.arange(5,36,6)
MODES = {"fixed":np.arange(36),"dense":np.arange(36),"hourly":HOURLY,
         "late":HOURLY[-3:],"offset":HOURLY,"estimate":HOURLY}


def timing():
    tracks,summary = [],[]
    for k,c in read(CLEAN/"index.json").items():
        t = np.load(CLEAN/(k+".npy"))[:,0]
        hours = (t-utc(DATES[c]))/3600
        tracks.append(dict(id=k,cloud=c,delay_hours=hours[0],
                           first6=int((hours<=6).sum()),first30=int((hours<=30).sum()),
                           tracked6=int((hours<=hours[0]+6).sum())))
    for c in DATES:
        rows = [r for r in tracks if r["cloud"]==c]
        summary.append(dict(cloud=c,n=len(rows),median_days=np.median([r["delay_hours"] for r in rows])/24,
                            **{k:sum(r[k]>=3 for r in rows) for k in ("first6","first30","tracked6")}))
    save_csv(ROOT/"availability.csv",tracks)
    save_csv(ROOT/"timing.csv",summary)


def state_at(net,env,kick,delay):
    parent = initial(np.zeros(3))
    if delay:
        parent = next(propagate(net,parent,env,.02,[delay],60.))
    parent[3:] += parent.new_tensor(kick)
    return parent


def recover(net,env,mode,obs):
    idx = MODES[mode]
    size = 3+int(mode!="fixed")+int(mode=="estimate")
    def unpack(x):
        delay = 60.+x[4] if size==5 else 60. if mode=="offset" else 0.
        return x[:3],.02*np.exp(x[3]) if size>=4 else .02,delay
    def residual(x):
        dv,area,delay = unpack(x)
        y = state_at(net,env,dv,delay)
        pred = np.stack([s[:3].numpy() for s in propagate(net,y,env,area,TIMES[idx],60.,start=delay)])
        return (pred-obs[idx]).ravel()
    bounds = np.array([np.inf]*3+[np.log(10.),60.])[:size]
    def jac(x):
        columns = []
        for i,h in enumerate([1e-5]*4+[.01]):
            if i==size:
                break
            d = np.eye(size)[i]*h
            a,b = np.maximum(x-d,-bounds),np.minimum(x+d,bounds)
            columns.append((residual(b)-residual(a))/(b[i]-a[i]))
        return np.stack(columns,axis=1)
    result = least_squares(residual,np.zeros(size),jac=jac,bounds=(-bounds,bounds),
                           x_scale="jac",max_nfev=60)
    return *unpack(result.x),result


def job(key):
    seed,i = key
    path = ROOT/f"s{seed}-{i}.json"
    if path.exists():
        return read(path)
    mass,kicks,areas = breakup(seed,12,10.)
    assert np.linalg.norm(mass@kicks)<1e-9
    net = Hybrid("fixed",forces={"j2","drag"})
    env = atmosphere(1.)
    truth = trajectory(net,env,kicks[i],areas[i],step=30.)
    obs = truth[:36]+np.random.default_rng([seed,i,1]).normal(0,10,(36,3))
    rows = []
    for mode in MODES:
        dv,area,delay,res = recover(net,env,mode,obs)
        y = state_at(net,env,dv,delay)
        end = next(propagate(net,y,env,area,[float(DAY)],60.,start=delay))
        rows.append(dict(seed=seed,fragment=i,mode=mode,mass=mass[i],true_area=areas[i],area=area,
                         **{f"true_{j}":v for j,v in enumerate(kicks[i])},
                         **{f"dv_{j}":v for j,v in enumerate(dv)},
                         delay=delay,kick_error=np.linalg.norm(dv-kicks[i]),
                         area_pct=100*abs(area/areas[i]-1),end_m=np.linalg.norm(end.numpy()[:3]-truth[-1]),
                         failed=int(not res.success),bound=int(np.isclose(area,[.002,.2]).any()),
                         nfev=res.nfev,rms=np.sqrt(np.mean(res.fun**2))))
    atomic(path,rows)
    return rows


def main():
    ROOT.mkdir(exist_ok=True)
    sources = [Path(__file__),Path("S05_PROTOCOL.md"),Path("research/simulator.py"),CLEAN/"index.json",
               *[Path("debris")/p for p in ("prepare.py","model.py","environment.py","fast_forecast.py")],
               *[CLEAN/(k+".npy") for k in read(CLEAN/"index.json")]]
    receipt(ROOT/"inputs.json",sources)
    timing()
    seeds = (11,12,13)
    keys = [(s,i) for s in seeds for i in range(12)]
    with ProcessPoolExecutor(4) as pool:
        rows = sum(pool.map(job,keys),[])
    assert len({(r["seed"],r["fragment"],r["mode"]) for r in rows})==len(rows)==216
    save_csv(ROOT/"individual.csv",rows)
    summary = []
    for seed in (*seeds,"all"):
        for mode in MODES:
            part = [r for r in rows if r["mode"]==mode and seed in ("all",r["seed"])]
            summary.append(dict(seed=seed,mode=mode,n=len(part),failed=sum(r["failed"] for r in part),
                                bound=sum(r["bound"] for r in part),
                                **{k:np.median([r[k] for r in part]) for k in
                                   ("kick_error","area_pct","end_m","delay","rms")}))
    save_csv(ROOT/"summary.csv",summary)
    receipt(ROOT/"complete.json",[ROOT/"inputs.json",*ROOT.glob("*.csv"),*ROOT.glob("s*-*.json")])


if __name__=="__main__":
    main()
