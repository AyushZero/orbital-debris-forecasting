"""S11 endpoint robustness test with a common forecast origin."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import torch
from research.s10_fit import AREA, angle, design, history, o, synthetic, track, utc

ROOT = Path("results/s11-v1")
CASES = ("clean", "p_plus", "p_minus", "phase_plus", "phase_minus", "drag_up", "drag_down")
METHODS = ("coupled", "prior", "splice", "guard", "switch")


def historical(x, weather):
    cutoff = int(x[-1, 0]//o.DAY)
    return o.context({**weather, cutoff: weather[cutoff-1]}, x[0], x[-1,0]-x[0,0], "observed")


def fixture(row, net, weather):
    h, case = row["peri"], row["case"]
    t = (np.arange(11.) if row["cadence"] == "daily" else np.array([0.,3.,7.,10.]))*o.DAY
    y = synthetic(h, h+200, 0)
    state = o.cartesian(torch.tensor(y)).numpy()
    x = np.column_stack((utc("2009-03-15")+t-t[-1], np.tile(state, (len(t),1))))
    args = o.inputs(net, historical(x, weather))
    area = {"drag_up": .12, "drag_down": .04}.get(case, AREA)
    end = o.reverse(y, t[-2:], area, *args)
    start = o.reverse(end[0], t[:-1], AREA, *args)
    x[:-1,1:] = np.stack([o.cartesian(torch.tensor(s)).numpy() for s in start])
    truth = o.predict(x, area, {"truth": np.zeros(3)}, net, weather, {3:3.*o.DAY})["truth",3]
    assert truth is not None
    sign = 1 if case.endswith("plus") else -1
    if case.startswith("phase_"):
        x[-1,1:] = o.adjust(state, sign*10000., 0.)
    if case.startswith("p_"):
        x[-1,1:] = o.adjust(state, 0., sign*500.)
    return x, np.r_[x[-1,0]+3*o.DAY, truth]


def fit(x, t, args):
    status, pair = design(x, t, AREA, args, True)
    d = o.solve(*pair, AREA, [0,1,2]) if pair is not None else np.zeros(3)
    state = x[-1,1:7]
    if d[0] or d[1]:
        state = o.adjust(state, d[0], d[1])
    return status, state, AREA*(1+d[2]), d


def gate(n, span, gap, full, prior, theta, dp, arc, scale):
    if n < 4 or span < 2*o.DAY or gap > 4*o.DAY:
        return "cadence"
    if full != "ok" or prior not in ("ok", "sparse"):
        return "fit"
    if abs(theta) > np.pi/2:
        return "angle"
    if abs(dp) <= 120:
        return "small"
    return "splice" if abs(arc) < .5*scale else "drift"


def choose(x, net, weather):
    t = x[:,0]-x[0,0]
    env = historical(x, weather)
    args = o.inputs(net, env)
    status, state, area, d = fit(x, t, args)
    base = (state, area)
    info = dict(n=len(x), origin=x[-1,0], full=status, prior="absent", reason="absent",
                shift=d[0], dp=d[1], area=area, gap=None, delta_p=None,
                arc_m=None, scale_m=None, prior_area=None)
    choices = {m:base for m in METHODS}
    if len(x) < 2:
        return info, choices
    code, prev, a, _ = fit(x[:-1], t[:-1], args)
    gap = t[-1]-t[-2]
    info.update(prior=code, gap=gap/o.DAY, prior_area=a)
    try:
        earlier = next(o.propagate(net, torch.tensor(prev), env, a, [t[-1]], 60.,
                                   start=t[-2])).numpy()
    except ArithmeticError:
        info["reason"] = "bridge_exit"
        return info, choices
    obs = x[-1,1:7]
    y = o.elements(torch.tensor(obs)).numpy()
    dp = o.elements(torch.tensor(earlier)).numpy()[0]-y[0]
    theta = angle(earlier, obs)
    arc = theta*np.linalg.norm(obs[:3])
    axis = y[0]/(1-y[1]**2-y[2]**2)
    scale = 1.5*np.sqrt(float(o.MU)/axis**3)*abs(dp)*gap
    reason = gate(len(x), t[-2], gap, status, code, theta, dp, arc, scale)
    info.update(reason=reason, delta_p=dp, arc_m=arc, scale_m=scale)
    choices["prior"] = (earlier, a)
    choices["splice"] = (o.adjust(obs, 0., dp), a)
    if reason == "splice":
        choices["guard"] = choices["splice"]
        choices["switch"] = choices["prior"]
    return info, choices


def one(row):
    path = ROOT/row["panel"]/(row["id"]+".json")
    if path.exists():
        return o.read(path)
    net, weather = o.setup()
    if row["panel"] == "dev":
        x, target = history(track(row["cloud"], row["id"]))
    else:
        x, target = fixture(row, net, weather)
    info, choices = choose(x, net, weather)
    dt = target[0]-x[-1,0]
    assert dt >= 2*o.DAY
    scores, cache = [], {}
    for m, (state, area) in choices.items():
        key = (*state, area)
        if key not in cache:
            start = np.r_[x[-1,0],state][None]
            cache[key] = o.predict(start, area, {"m":np.zeros(3)}, net, weather, {0:dt})["m",0]
        pred = cache[key]
        score = dict(**row, method=m, days=dt/o.DAY, failed=int(pred is None), km=o.g.FAIL_KM,
                     radial=None, along=None, normal=None, phase_rad=None)
        if pred is not None:
            v = o.rtn(pred, target[1:7])
            score.update(km=np.linalg.norm(v), radial=v[0], along=v[1], normal=v[2],
                         phase_rad=angle(pred, target[1:7]))
        scores.append(score)
    result = dict(**row, **info, starts={m:[s.tolist(),a] for m,(s,a) in choices.items()}, scores=scores)
    o.atomic(path, result)
    return result


def main(panel):
    assert panel in ("dev","synthetic")
    dest = ROOT/panel
    dest.mkdir(parents=True, exist_ok=True)
    files = [Path(__file__), Path("S11_PROTOCOL.md"), o.data.CLEAN/"weather.json",
             *Path("debris").glob("*.py"), *[Path("research")/(m+".py") for m in
             ("s10_fit", "s09_arcs", "s09_physics", "s07_orbit", "s04g_state", "compiled_orbit",
              "s04_score", "s07_freeze", "area2_rollout")]]
    if panel == "dev":
        files.append(o.OLD/"train.csv")
        rows = [dict(panel=panel, id=r["id"], cloud=r["cloud"]) for r in o.load(files[-1])
                if r["split"]=="fit"]
        files += [o.data.CLEAN/(r["id"]+".npy") for r in rows]
    else:
        rows = [dict(panel=panel, id=f"{h}_{cad}_{case}", peri=h, cadence=cad, case=case)
                for h in (350,550,800) for cad in ("daily","sparse") for case in CASES]
    assert len(rows)==len({r["id"] for r in rows})==(146 if panel=="dev" else 42)
    o.receipt(dest/"inputs.json",files)
    audit, scores = [], []
    with ProcessPoolExecutor(5) as pool:
        for i,(row,r) in enumerate(zip(rows,pool.map(one,rows)),1):
            assert row["id"]==r["id"] and tuple(r["starts"])==METHODS
            audit.append({k:v for k,v in r.items() if k not in ("scores","starts")})
            scores.extend(r["scores"])
            if i%32==0:
                o.log(f"S11a {panel} {i} checked.")
    o.save_csv(dest/"audit.csv",audit)
    o.save_csv(dest/"individual.csv",scores)
    o.receipt(dest/"complete.json",[dest/"inputs.json",dest/"individual.csv",dest/"audit.csv",
                                   *[dest/(r["id"]+".json") for r in rows]])
    o.log(f"S11a {panel} {len(scores)} scores verified.")


if __name__=="__main__":
    main(sys.argv[1])
