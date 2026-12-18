"""Linearized prefix orbit determination with a chronological validation arc."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import torch
from numba import njit
from debris.prepare import atomic, DAY
from debris.model import elements, cartesian, R
from debris.run import prefix, context
from research.compiled_orbit import rate, inputs, propagate
from research.s04_score import setup, rtn
from research.s04_fit import ROOT as OLD, data, read, load, save_csv, seal, digest, g

ROOT = Path("results/s04g-v1")


@njit(cache=True)
def reverse(y, times, area, env, net):
    out = np.empty((len(times),6))
    out[-1] = y
    feat = np.zeros(4)
    t = times[-1]
    for i in range(len(times)-2,-1,-1):
        while t > times[i]:
            end = max(times[i], t-60.)
            h = end-t
            a = rate(t,y,area,0.,env,net,feat)
            b = rate(t+h/2,y+h*a/2,area,0.,env,net,feat)
            c = rate(t+h/2,y+h*b/2,area,0.,env,net,feat)
            d = rate(end,y+h*c,area,0.,env,net,feat)
            y = y+h/6*(a+2*b+2*c+d)
            t = end
            radius = y[0]/(1+y[1]*np.cos(y[5])+y[2]*np.sin(y[5]))
            if not R+120000 < radius <= R+2100000:
                raise ArithmeticError("reverse domain")
        out[i] = y
    return out


def adjust(state, phase, dp):
    y = elements(torch.tensor(state))
    y[5] += phase/np.linalg.norm(state[:3])
    y[0] += dp
    return cartesian(y).numpy()


def solve(A,b):
    # One km residual scale, zero-centred 1 km phase and 10 m p priors.
    scale = np.array([1000.,10.])
    z = A*scale/1000
    u = np.linalg.lstsq(np.vstack((z,np.eye(2))),np.r_[b/1000,0.,0.],rcond=None)[0]
    return np.clip(u,-3,3)*scale, np.linalg.cond(z)


def fit(x,net,area,weather):
    """x ends at the fitting cutoff. Cap weather at the preceding UTC day."""
    times = x[:,0]-x[0,0]
    if len(x)<3 or times[-1]<2*DAY:
        return dict(status="sparse",phase=0.,dp=0.)
    last = int(x[-1,0]//DAY)
    past = {**weather,last:weather[last-1]}
    args = inputs(net,context(past,x[0],times[-1],"observed"))
    y = elements(torch.tensor(x[-1,1:7])).numpy()
    r,v = x[:,1:4],x[:,4:7]
    tangent = np.cross(np.cross(r,v),r)
    tangent /= np.linalg.norm(tangent,axis=1)[:,None]

    def residual(phase,dp):
        z = y.copy()
        z[5] += phase/np.linalg.norm(r[-1])
        z[0] += dp
        states = reverse(z,times,area,*args)
        pred = np.stack([cartesian(torch.from_numpy(s)).numpy()[:3] for s in states])
        return np.sum((pred-r)*tangent,axis=1)

    try:
        base = residual(0.,0.)
        A = np.column_stack(((residual(100.,0.)-base)/100,residual(0.,1.)-base))
    except ArithmeticError:
        return dict(status="domain",phase=0.,dp=0.)
    (phase,dp),cond = solve(A,-base)
    if not np.isfinite(cond) or cond>1000 or np.max(abs(base))>500000:
        return dict(status="unstable",phase=0.,dp=0.)
    return dict(status="ok",phase=phase,dp=dp,condition=cond,
                before=np.sqrt(np.mean(base**2)),after=np.sqrt(np.mean((base+A@[phase,dp])**2)),
                drift_m_day=np.polyfit(times/DAY,base,1)[0],
                clipped=int(abs(phase)==3000 or abs(dp)==30))


def audit(row):
    k = row["id"]
    path = ROOT/"audit"/(k+".json")
    if path.exists():
        return read(path)
    models,weather = setup("fengyun")
    net = models["fixed"]
    x = data.track(row["cloud"],k)
    x = x[:prefix(x)[0]+1]
    hist = x[x[:,0]<=x[-1,0]-2*DAY]
    dt = x[-1,0]-hist[-1,0]
    env = context(weather,hist[-1],dt,"persistence")
    rows = []
    for days in (14,7):
        part = hist[hist[:,0]>=hist[-1,0]-days*DAY]
        result = fit(part,net,.02,weather)
        rec = dict(id=k,cloud=row["cloud"],days=days,n=len(part),
                   span=(part[-1,0]-part[0,0])/DAY,gap=dt/DAY,**result)
        for mode in ("raw","fit"):
            state = hist[-1,1:7]
            if mode=="fit" and result["status"]=="ok":
                state = adjust(state,result["phase"],result["dp"])
            try:
                final = next(propagate(net,torch.tensor(state),env,.02,[dt],60.))
                vec = rtn(final.numpy(),x[-1,1:7])
                rec[mode] = float(np.linalg.norm(vec))
                rec[mode+"_along"] = vec[1]
            except ArithmeticError:
                rec[mode] = g.FAIL_KM
        rows.append(rec)
    atomic(path,rows)
    return rows


def receipt(path,files):
    seal(path,{p.as_posix():digest(p) for p in files})
    g.verify(path)


def main():
    dest = ROOT/"audit"
    dest.mkdir(parents=True,exist_ok=True)
    train = load(OLD/"train.csv")
    g.verify(OLD/"frozen.json")
    assert len({r["id"] for r in train})==len(train)==146
    receipt(dest/"inputs.json",[Path(__file__),OLD/"train.csv",data.CLEAN/"weather.json",
            Path("research/compiled_orbit.py"),*[data.CLEAN/(r["id"]+".npy") for r in train]])
    with ProcessPoolExecutor(4) as pool:
        rows = sum(pool.map(audit,train),[])
    assert len(rows)==292
    save_csv(ROOT/"audit.csv",rows)
    receipt(dest/"complete.json",[dest/"inputs.json",ROOT/"audit.csv",
            *[dest/(r["id"]+".json") for r in train]])


if __name__=="__main__":
    main()
