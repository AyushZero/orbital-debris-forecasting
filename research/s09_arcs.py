"""One bounded reverse-arc update, with shared area and local state offsets."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import torch
from scipy.linalg import block_diag
from scipy.optimize import lsq_linear
from research import s07_orbit as orbit
from research.s07_orbit import (STEP,SCALE,DAY,setup,context,inputs,elements,cartesian,reverse,phase,
                               prefix,data,OLD,load,read,receipt,atomic,g,save_csv,log)
from research.s09_physics import ROOT
from research.s07_freeze import track

METHODS = ("raw","full","last","segmented","rescue")


def windows(t):
    right = len(t)-1
    while right>0:
        left = int(np.searchsorted(t,t[right]-3*DAY))
        yield left,right
        right = min(left,right-1)


def design(x,t,area,args,full=False):
    if len(x)<(4 if full else 3) or t[-1]-t[0]<(5 if full else 1)*DAY:
        return "sparse",None
    y = elements(torch.tensor(x[-1,1:7])).numpy()
    def residual(delta):
        z = y.copy()
        z[5] += delta[0]/np.linalg.norm(x[-1,1:4])
        z[0] += delta[1]
        states = reverse(z,t,area*(1+delta[2]),*args)
        pred = np.stack([cartesian(torch.from_numpy(s)).numpy()[:3] for s in states])
        return phase(pred,x,True)[:2]
    try:
        b,theta = residual(np.zeros(3))
        if np.max(abs(theta))>np.pi/2:
            return "angle",None
        J = np.column_stack([(residual(d)[0]-b)/h for d,h in zip(np.diag(STEP),STEP)])
    except ArithmeticError:
        return "domain",None
    if not np.isfinite(J).all() or not np.isfinite(b).all():
        return "invalid",None
    return "ok",(J,b)


def solve_arcs(arcs,area):
    if not arcs:
        return np.zeros(3)
    state = block_diag(*[J[:,:2] for J,b in arcs])
    drag = np.concatenate([J[:,2] for J,b in arcs])
    residual = np.concatenate([b for J,b in arcs])
    scales = np.r_[np.tile(SCALE[:2],len(arcs)),SCALE[2]]
    A = np.column_stack((state,drag))*scales/2000
    upper = np.full(len(scales),3.)
    lower = -upper
    lower[-1] = (max(.1,.002/area)-1)/SCALE[2]
    upper[-1] = (min(2.5,.2/area)-1)/SCALE[2]
    result = lsq_linear(np.vstack((A,np.eye(len(scales)))),np.r_[-residual/2000,np.zeros(len(scales))],
                        bounds=(lower,upper),method="bvls")
    if not result.success:
        raise RuntimeError(result.message)
    return (result.x*scales)[[0,1,-1]]


def estimate(x,area,net,weather):
    t = x[:,0]-x[0,0]
    cutoff = int(x[-1,0]//DAY)
    args = inputs(net,context({**weather,cutoff:weather[cutoff-1]},x[0],t[-1],"observed"))
    status,full = design(x,t,area,args,True)
    offsets = solve_arcs([full] if full else [],area)
    used,details = [],[]
    covered = set()
    for left,right in windows(t):
        code,arc = design(x[left:right+1],t[left:right+1],area,args)
        details.append(dict(left=left,right=right,status=code))
        if code!="ok":
            if len(details)==1:
                break
            continue
        J,b = arc
        keep = np.array([j not in covered for j in range(left,right+1)])
        covered.update(range(left,right+1))
        used.append((J[keep],b[keep]))
    short = solve_arcs(used[:1],area)
    segmented = solve_arcs(used,area)
    rescue = segmented if status in ("angle","domain") else offsets
    params = dict(raw=np.zeros(3),full=offsets,last=short,segmented=segmented,rescue=rescue)
    return dict(full=status,last=details[0]["status"] if details else "sparse",
                arcs=len(used),observations=len(covered),segments=details,
                params={m:p.tolist() for m,p in params.items()})


def history(x):
    part = x[:prefix(x)[0]+1]
    return part[part[:,0]<=part[-1,0]-2*DAY],part[-1]


def one(job):
    panel,row = job
    k,c = row["id"],row["cloud"]
    path = ROOT/panel/(k+".json")
    if path.exists():
        return read(path)
    net,weather = setup()
    x = track(c,k)
    if panel=="dev":
        hist,target = history(x)
        area = .08
    else:
        hist = x[:prefix(x)[0]+1]
        area = float(row["area"])
        assert hist[-1,0]==float(row["origin"])
    result = estimate(hist,area,net,weather)
    result.update(id=k,cloud=c,area=area,n=len(hist),origin=hist[-1,0])
    if panel=="dev":
        dt = target[0]-hist[-1,0]
        assert dt>=2*DAY
        result["scores"] = evaluate(result,hist,{0:target},net,weather)
    atomic(path,result)
    return result


def evaluate(r,hist,targets,net,weather):
    if not targets:
        return []
    times = {h:target[0]-hist[-1,0] for h,target in targets.items()}
    assert hist[-1,0]==r["origin"] and min(times.values())>0
    unique = {tuple(p):m for m,p in r["params"].items()}
    pred = orbit.predict(hist,r["area"],{m:k for k,m in unique.items()},net,weather,times)
    rows = []
    for m,p in r["params"].items():
        for h,target in targets.items():
            y = pred[unique[tuple(p)],h]
            score = dict(id=r["id"],cloud=r["cloud"],method=m,horizon=h,days=times[h]/DAY,
                         area=r["area"]*(1+p[2]),shift=p[0],dp=p[1],failed=int(y is None),km=g.FAIL_KM)
            if y is not None:
                v = orbit.rtn(y,target[1:7])
                score.update(km=float(np.linalg.norm(v)),along=v[1])
            rows.append(score)
    return rows


def main(panel):
    dest = ROOT/panel
    dest.mkdir(exist_ok=True)
    source = OLD/"train.csv" if panel=="dev" else ROOT/"selection"/(panel+".csv")
    rows = load(source)
    assert len(rows)==len({r["id"] for r in rows})==(146 if panel=="dev" else 64)
    paths = [Path(__file__),Path("S09B_PROTOCOL.md"),source,data.CLEAN/"weather.json",
             *Path("debris").glob("*.py"),*[Path("research")/(k+".py") for k in
              ("s07_orbit","s04g_state","compiled_orbit","s07_freeze","s04_score","area2_rollout")]]
    if panel=="dev":
        paths += [data.CLEAN/(r["id"]+".npy") for r in rows]
    else:
        paths.append(ROOT/"selection/complete.json")
        g.verify(paths[-1])
    receipt(dest/"inputs.json",paths)
    audit,table = [],[]
    with ProcessPoolExecutor(5) as pool:
        for i,(row,r) in enumerate(zip(rows,pool.map(one,[(panel,row) for row in rows])),1):
            assert r["id"]==row["id"] and tuple(r["params"])==METHODS
            audit.append({k:v for k,v in r.items() if k not in ("segments","params","scores")})
            table.extend(r.get("scores",[]))
            if i%32==0:
                log(f"S09b {panel} {i}/{len(rows)} arc fits checked.")
    save_csv(dest/"audit.csv",audit)
    if panel=="dev":
        assert len(table)==730
        save_csv(dest/"individual.csv",table)
    receipt(dest/"complete.json",[dest/"inputs.json",*dest.glob("*.csv"),*[dest/(r["id"]+".json") for r in rows]])
    log(f"S09b {panel} {len(rows)} decisions saved. Development scores in this run {len(table)}.")


if __name__=="__main__":
    main(sys.argv[1])
