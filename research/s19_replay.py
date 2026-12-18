"""S19 frozen component ablations and phase histories."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import torch
from research.s13_score import setup, track, o, DATA, environment, integrate, FIXED
from research.s18_score import DEST as SCORES
from research.s18_train import seal

ROOT = Path("results/s19-v1")
OUT = ROOT/"replay"
SUPPORT = Path("results/s14-v1/support")
TOL = {1:.5,3:1.,7:.5,30:1.}


def variants(shift,dp,area):
    return dict(raw=(0.,0.,.08),state=(shift,dp,.08),
                area=(0.,0.,area),s13=(shift,dp,area))


def geometry(rtn,radius):
    r,t,n = rtn
    planar = np.hypot(radius+r,t)
    return dict(angle=float(np.degrees(np.arctan2(t,radius+r))),
                radius_diff=float(np.hypot(planar,n)-radius),
                radial=float(r),along=float(t),normal=float(n))


def state(y):
    return o.cartesian(torch.from_numpy(y)).numpy()


def drift(y,area,env,step,times):
    # Keep all interior readouts off the main RK4 trajectory.
    t = 0.
    for end in times:
        grid = int(end//step)*step
        try:
            if grid>t:
                y = integrate(y,t,grid,step,area,env,FIXED,False)[0]
                t = grid
            z = integrate(y,t,end,step,area,env,FIXED,False)[0] if end>t else y
        except ArithmeticError:
            # Isolate the first bad grid endpoint without changing integration steps.
            while t<end:
                stop = min(t+step,end)
                try:
                    y = integrate(y,t,stop,step,area,env,FIXED,False)[0]
                except ArithmeticError:
                    yield None,dict(exit_days=stop/o.DAY,last_km=(np.linalg.norm(state(y)[:3])-o.R)/1000)
                    return
                t = stop
            raise
        yield state(z),None


def one(job):
    k,rows = job
    dest = OUT/(k+".json")
    receipt = OUT/(k+".sha.json")
    if receipt.exists():
        o.g.verify(receipt)
        return o.read(dest)
    torch.set_num_threads(1)
    rec = o.read(DATA/(k+".json"))
    x = track(rec["cloud"],k)
    i = o.prefix(x)[0]
    start = x[i,:7]
    np.testing.assert_array_equal(start,rec["origin"])
    times = x[:,0]-start[0]
    assert np.all(np.diff(times)>0)
    base = o.elements(torch.tensor(start[1:])).numpy()
    scores,trace = [],[]
    by = {int(r["horizon"]):r for r in rows}
    assert len(by)==len(rows) and 30 in by
    for h,tol in TOL.items():
        j = int(np.argmin(abs(times-h*o.DAY)))
        assert (abs(times[j]-h*o.DAY)<=tol*o.DAY)==(h in by)
        if h not in by:
            continue
        r = by[h]
        assert r["status"]==rec["status"] and r["cloud"]==rec["cloud"]
        dt = times[j]
        assert dt/o.DAY==float(r["days"]) and j>i
        if h==30:
            net,weather = setup()
            env = o.inputs(net,o.context(weather,start,dt,"persistence"))[0]
        else:
            np.testing.assert_array_equal(x[j,:7],rec["targets"][str(h)])
            env = environment(k)
        params = tuple(float(r[m]) for m in ("shift","dp","area"))
        if rec["status"]!="ok":
            assert params==(0.,0.,.08)
        methods = variants(*params) if h==30 else {"s13":params}
        if h==30:
            methods["half"] = params
        for m,(shift,dp,area) in methods.items():
            y = base.copy()
            y[5] += shift/np.linalg.norm(start[1:4])
            y[0] += dp
            step = 30. if m=="half" else 60.
            out = dict(id=k,cloud=r["cloud"],status=r["status"],horizon=h,days=dt/o.DAY,
                       method=m,shift=shift,dp=dp,area=area,failed=0,km=None,
                       exit_days=None,last_km=None,angle=None,radius_diff=None,
                       radial=None,along=None,normal=None)
            path = h==30 and m=="s13"
            ix = range(i,j+1) if path else [j]
            for l,(pred,error) in zip(ix,drift(y,area,env,step,times[list(ix)])):
                if error:
                    out.update(**error,failed=1,km=o.g.FAIL_KM)
                    break
                target = x[l,1:7]
                rtn = o.rtn(pred,target)
                geo = geometry(rtn,np.linalg.norm(target[:3])/1000)
                if path:
                    trace.append(dict(id=k,days=times[l]/o.DAY,**geo))
                if l==j:
                    out.update(**geo,km=np.linalg.norm(rtn))
            assert out["km"] is not None
            if m=="s13":
                assert out["failed"]==int(r["failed"])
                for key in (["km"] if out["failed"] else ["km","radial","along","normal"]):
                    np.testing.assert_allclose(out[key],float(r[key]),rtol=1e-9,atol=1e-6)
            scores.append(out)
    angles = np.degrees(np.unwrap(np.radians([a["angle"] for a in trace])))
    for a,u in zip(trace,angles):
        a["unwrapped"] = float(u)
    result = dict(scores=scores,trace=trace)
    o.atomic(dest,result)
    o.receipt(receipt,[OUT/"inputs.json",dest])
    return result


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    files = [d/"complete.json" for d in (SCORES,DATA,SUPPORT)]
    files += [SCORES/"locked.json",Path("results/s15-v1/data/locked.json")]
    for p in files:
        o.g.verify(p)
    jobs = {}
    for r in o.load(SCORES/"individual.csv"):
        if r["method"]=="s13":
            jobs.setdefault(r["id"],[]).append(r)
    assert len(jobs)==105
    seal(OUT/"inputs.json",files+[Path(__file__),Path("S19_PROTOCOL.md"),
          Path("research/compiled_orbit.py"),Path("research/s13_score.py"),
          *[o.data.CLEAN/(k+".npy") for k in jobs]])
    scores,trace = [],[]
    with ProcessPoolExecutor(5) as pool:
        for i,result in enumerate(pool.map(one,jobs.items()),1):
            scores.extend(result["scores"])
            trace.extend(result["trace"])
            if i%35==0:
                o.log(f"S19a {i}/105 trajectories checked.")
    assert len(scores)==378+4*105
    o.save_csv(OUT/"scores.csv",scores)
    o.save_csv(OUT/"trace.csv",trace)
    seal(OUT/"complete.json",[OUT/"inputs.json",OUT/"scores.csv",OUT/"trace.csv",
                              *[OUT/(k+".sha.json") for k in jobs]])
    o.log(f"S19a verified 378 S13 scores plus 420 diagnostics and {len(trace)} phase samples.")


if __name__=="__main__":
    main()
