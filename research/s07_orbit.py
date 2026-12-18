"""Prefix-only linearized force/state fit and free validation forecasts."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import torch
from scipy.optimize import lsq_linear
from debris.model import MU,R,elements,cartesian
from debris.prepare import atomic, DAY
from debris.run import context,prefix
from research.compiled_orbit import inputs,propagate
from research.area2_rollout import setup
from research.catalogue_reference import label
from research.s04g_state import reverse,adjust,receipt
from research.s04_score import rtn
from research.s07_crossfit import ROOT,OLD,data,g,load,read,save_csv,log

SCALE = np.array([1000.,20.,.5])
STEP = np.array([100.,1.,.01])
MASKS = {"control":[],"state":[0,1],"area":[2],"coupled":[0,1,2]}


def solve(J,b,area,cols):
    sol = np.zeros(3)
    if not cols:
        return sol
    lower = np.array([-3.,-3.,max(.1,.002/area)*2-2])
    upper = np.array([3.,3.,min(2.5,.2/area)*2-2])
    A = np.vstack([J[:,cols]*SCALE[cols]/2000,np.eye(len(cols))])
    res = lsq_linear(A,np.r_[-b/2000,np.zeros(len(cols))],
                     bounds=(lower[cols],upper[cols]),method="bvls")
    if not res.success:
        raise RuntimeError(res.message)
    sol[cols] = res.x*SCALE[cols]
    return sol


def phase(pred,x,back):
    r,v = x[:,1:4],x[:,4:7]
    radius = np.linalg.norm(r,axis=1)
    tangent = np.cross(np.cross(r,v),r)
    tangent /= np.linalg.norm(tangent,axis=1)[:,None]
    along = np.sum(pred*tangent,axis=1)
    raw = np.arctan2(along,np.sum(pred*r,axis=1)/radius)
    angle = np.unwrap(raw[::-1])[::-1] if back else np.unwrap(raw)
    return angle*radius,angle,along


def describe(pred,x,back):
    b,angle,along = phase(pred,x,back)
    t = (x[:,0]-x[0,0])/DAY
    return dict(curvature=2*np.polyfit(t,b/1000,2)[0],max_angle=max(abs(angle)),
                projection_km=max(abs(b-along))/1000,wrap=int(max(abs(angle))>np.pi))


def estimate(x,area,net,weather):
    out = {m:np.zeros(3) for m in MASKS}
    t = x[:,0]-x[0,0]
    y = elements(torch.tensor(x[-1,1:7])).numpy()
    info = dict(perigee=(y[0]/(1+np.hypot(*y[1:3]))-R)/1000,n=len(x),span=t[-1]/DAY)
    if len(x)<4 or t[-1]<5*DAY:
        return dict(info,status="sparse"),out
    last = int(x[-1,0]//DAY)
    env = context({**weather,last:weather[last-1]},x[0],t[-1],"observed")
    args = inputs(net,env)
    def backward(d):
        z = y.copy()
        z[5] += d[0]/np.linalg.norm(x[-1,1:4])
        z[0] += d[1]
        states = reverse(z,t,area*(1+d[2]),*args)
        return np.stack([cartesian(torch.from_numpy(s)).numpy()[:3] for s in states])
    try:
        pred = np.stack([s.numpy()[:3] for s in propagate(net,torch.tensor(x[0,1:7]),env,area,t,60.)])
        info.update({"forward_"+k:v for k,v in describe(pred,x,False).items()})
    except ArithmeticError:
        info["forward_failed"] = 1
    try:
        base = backward(np.zeros(3))
        info.update(describe(base,x,True))
        if info["max_angle"]>np.pi/2:
            return dict(info,status="angle"),out
        b = phase(base,x,True)[0]
        def design(step):
            return np.column_stack([(phase(backward(d),x,True)[0]-b)/h
                                    for d,h in zip(np.diag(step),step)])
        J = design(STEP)
        half = design(STEP/2)
    except ArithmeticError:
        return dict(info,status="domain"),out
    rel = np.linalg.norm(J-half,axis=0)/np.maximum(np.linalg.norm(half,axis=0),1e-12)
    if not np.isfinite(J).all() or not np.isfinite(rel).all():
        return dict(info,status="invalid"),out
    cond = np.linalg.cond(J*SCALE)
    info.update(condition=float(cond) if np.isfinite(cond) else None,
                fd_phase=rel[0],fd_p=rel[1],fd_area=rel[2],
                correlation=float(np.corrcoef(J[:,1],J[:,2])[0,1]) if np.std(J[:,2]) else None)
    for m,cols in MASKS.items():
        out[m] = solve(J,b,area,cols)
    return dict(info,status="ok"),out


def predict(x,area,params,net,weather,targets):
    env = context(weather,x[-1],max(targets.values()),"persistence")
    preds = {}
    for method,(shift,dp,da) in params.items():
        initial = x[-1,1:7]
        if shift or dp:
            initial = adjust(initial,shift,dp)
        for horizon,dt in targets.items():
            stops = [*range(DAY,int(dt),DAY),dt]
            try:
                preds[method,horizon] = list(propagate(net,torch.tensor(initial),env,
                                              area*(1+da),stops,60.))[-1].numpy()
            except ArithmeticError:
                preds[method,horizon] = None
    return preds


def one(row):
    path = ROOT/"orbit"/(row["id"]+".json")
    if path.exists():
        return read(path)
    net,weather = setup()
    area = float(row["area"])
    track = data.track(row["cloud"],row["id"])
    i = prefix(track)[0]
    x = track[:i+1]
    info,params = estimate(x,area,net,weather)
    indices = {h:j for h in (7,30) if (j:=label(track,i,h)) is not None}
    assert 30 in indices
    targets = {h:track[j,0]-x[-1,0] for h,j in indices.items()}
    preds = predict(x,area,params,net,weather,targets)
    scores = []
    for (m,h),pred in preds.items():
        shift,dp,da = params[m]
        r = dict(id=row["id"],cloud=row["cloud"],method=m,horizon=h,days=targets[h]/DAY,
                 phase=shift,dp=dp,area=area*(1+da),failed=int(pred is None),km=g.FAIL_KM)
        if pred is not None:
            vec = rtn(pred,track[indices[h],1:7])
            r.update(km=float(np.linalg.norm(vec)),radial=vec[0],along=vec[1],normal=vec[2])
        scores.append(r)
    result = dict(audit=dict(**row,**info),scores=scores)
    atomic(path,result)
    return result


def main():
    dest = ROOT/"orbit"
    dest.mkdir(parents=True,exist_ok=True)
    for name in ("inputs","complete"):
        g.verify(ROOT/"crossfit"/(name+".json"))
    rows = load(ROOT/"crossfit/choices.csv")
    baseline = {r["id"]:r for r in load(OLD/"train.csv")}
    paths = [Path(__file__),ROOT/"crossfit/complete.json",data.CLEAN/"weather.json",
             *[data.CLEAN/(r["id"]+".npy") for r in rows],*Path("debris").glob("*.py"),
             *[Path("research")/(m+".py") for m in ("compiled_orbit","s04g_state","s04_score",
                                                     "area2_rollout","catalogue_reference")]]
    receipt(dest/"inputs.json",paths)
    scores,audit = [],[]
    with ProcessPoolExecutor(4) as pool:
        for i,(row,result) in enumerate(zip(rows,pool.map(one,rows)),1):
            assert result["audit"]["id"]==row["id"]
            thirty = [s for s in result["scores"] if s["horizon"]==30]
            assert {s["method"] for s in thirty}==set(MASKS)
            ctrl = next(s for s in thirty if s["method"]=="control")
            expected = baseline[row["id"]][row["index"]]
            np.testing.assert_allclose(ctrl["km"],float(expected or g.FAIL_KM),atol=1e-6,rtol=1e-9)
            scores.extend(result["scores"])
            audit.append(result["audit"])
            if i%25==0:
                log(f"S07a2 {i}/146 forecasts and grid replays checked.")
    save_csv(dest/"individual.csv",scores)
    save_csv(dest/"audit.csv",audit)
    receipt(dest/"complete.json",[dest/"inputs.json",dest/"individual.csv",dest/"audit.csv",
                                 *[dest/(r["id"]+".json") for r in rows]])
    log(f"S07a2 verified {len(scores)} forecasts and {sum(s['failed'] for s in scores)} failures.")


if __name__=="__main__":
    main()
