"""S10 training-only state/drag decomposition and bounded nonlinear checks."""
import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import torch
from scipy.optimize import lsq_linear
from debris.prepare import utc
from research import s07_orbit as o
from research.s09_arcs import history, design, track
from research.s09_physics import synthetic

ROOT = Path("results/s10-v1")
AREA = .08
LO = np.array([-3., -3., -1.8])
HI = np.array([3., 3., 3.])


def environment(x, net, weather):
    last = int(x[-1, 0] // o.DAY)
    return o.inputs(net, o.context({**weather, last: weather[last-1]}, x[0],
                                   x[-1, 0]-x[0, 0], "observed"))


def fixture(row, net, weather):
    t = np.arange(11)*float(o.DAY)
    y = synthetic(row["peri"], row["peri"]+200, 0)
    state = o.cartesian(torch.tensor(y)).numpy()
    x = np.column_stack((utc("2009-03-15") + t-t[-1], np.tile(state, (11, 1))))
    truth = row["truth"]
    states = o.reverse(y, t, truth, *environment(x, net, weather))
    x[:, 1:] = np.stack([o.cartesian(torch.tensor(s)).numpy() for s in states])
    future = o.predict(x, truth, {"truth": np.zeros(3)}, net, weather,
                       {3: 3.*o.DAY})["truth", 3]
    assert future is not None
    x[-1, 1:] = o.adjust(state, 1000*row["sign"], 20*row["sign"])
    return x, np.r_[x[-1, 0]+3*o.DAY, future], state


def objective(b, d):
    return float(np.sum((b/2000)**2) + np.sum((d/o.SCALE)**2))


def proposal(J, b, center):
    c = center/o.SCALE
    A = J*o.SCALE/2000
    sol = lsq_linear(np.vstack((A, np.eye(3))), np.r_[A@c-b/2000, np.zeros(3)],
                     bounds=(np.maximum(c-1, LO), np.minimum(c+1, HI)), method="bvls")
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol.x*o.SCALE


def fit(x, net, weather):
    t = x[:, 0]-x[0, 0]
    args = environment(x, net, weather)
    status, pair = design(x, t, AREA, args, True)
    info = dict(status=status, condition=None, correlation=None, rejected=0, extra=0,
                raw_loss=None, coupled_loss=None, checked_loss=None, refined_loss=None)
    out = {m: np.zeros(3) for m in (*o.MASKS, "checked", "refined")}
    if status != "ok":
        return out, info
    J, b = pair
    cond = np.linalg.cond(J*o.SCALE)
    info["condition"] = float(cond) if np.isfinite(cond) else None
    if np.all(np.std(J[:, 1:], axis=0)>0):
        info["correlation"] = float(np.corrcoef(J[:, 1:].T)[0, 1])
    for m, cols in o.MASKS.items():
        out[m] = o.solve(J, b, AREA, cols)
    y = o.elements(torch.tensor(x[-1, 1:7])).numpy()

    def evaluate(d):
        info["extra"] += 1
        z = y.copy()
        z[5] += d[0]/np.linalg.norm(x[-1, 1:4])
        z[0] += d[1]
        try:
            states = o.reverse(z, t, AREA*(1+d[2]), *args)
            pos = np.stack([o.cartesian(torch.from_numpy(s)).numpy()[:3] for s in states])
            r, angle, _ = o.phase(pos, x, True)
            if np.isfinite(r).all() and max(abs(angle)) <= np.pi/2:
                return r
        except ArithmeticError:
            pass
        info["rejected"] += 1
        return None

    center, residual = out["control"], b
    loss = info["raw_loss"] = objective(b, center)
    for fraction in (1., .5):
        d = out["coupled"]*fraction
        r = evaluate(d)
        if r is not None:
            value = objective(r, d)
            if fraction == 1:
                info["coupled_loss"] = value
            if value < loss:
                center, residual, loss = d, r, value
    out["checked"] = out["refined"] = center
    info["checked_loss"] = info["refined_loss"] = loss
    steps = np.where(center > 0, -o.STEP, o.STEP)
    trials = [evaluate(center+d) for d in np.diag(steps)]
    if all(r is not None for r in trials):
        J2 = np.column_stack([(r-residual)/h for r, h in zip(trials, steps)])
        d = proposal(J2, residual, center)
        r = evaluate(d)
        if r is not None and objective(r, d) < loss:
            out["refined"] = d
            info["refined_loss"] = objective(r, d)
    return out, info


def angle(state, truth):
    radial, along, _ = o.rtn(state, truth)
    return np.arctan2(along, np.linalg.norm(truth[:3])/1000+radial)


def one(row):
    path = ROOT/row["panel"]/(row["id"]+".json")
    if path.exists():
        return o.read(path)
    net, weather = o.setup()
    if row["panel"] == "dev":
        x, target = history(track(row["cloud"], row["id"]))
        reference = x[-1, 1:7]
    else:
        x, target, reference = fixture(row, net, weather)
    params, info = fit(x, net, weather)
    dt = target[0]-x[-1, 0]
    assert dt >= 2*o.DAY
    pred = o.predict(x, AREA, params, net, weather, {0: dt})
    scores = []
    for m, (shift, dp, da) in params.items():
        y = pred[m, 0]
        s = dict(**row, method=m, days=dt/o.DAY, shift=shift, dp=dp, area=AREA*(1+da),
                 failed=int(y is None), km=o.g.FAIL_KM, radial=None, along=None,
                 normal=None, phase_rad=None, drift_rad_day=None)
        if y is not None:
            v = o.rtn(y, target[1:7])
            theta = angle(y, target[1:7])
            change = theta-angle(o.adjust(x[-1, 1:7], shift, dp), reference)
            s.update(km=np.linalg.norm(v), radial=v[0], along=v[1], normal=v[2],
                     phase_rad=theta, drift_rad_day=np.arctan2(np.sin(change), np.cos(change))/s["days"])
        scores.append(s)
    result = dict(**row, n=len(x), origin=x[-1, 0], **info, scores=scores)
    o.atomic(path, result)
    return result


def main(panel):
    assert panel in ("dev", "synthetic")
    dest = ROOT/panel
    dest.mkdir(parents=True, exist_ok=True)
    files = [Path(__file__), Path("S10_PROTOCOL.md"), o.data.CLEAN/"weather.json",
             *Path("debris").glob("*.py"), *[Path("research")/(m+".py") for m in
             ("s09_arcs", "s09_physics", "s07_orbit", "s04g_state", "compiled_orbit",
              "s04_score", "s07_freeze", "area2_rollout")]]
    if panel == "dev":
        files.append(o.OLD/"train.csv")
        rows = [dict(panel=panel, id=r["id"], cloud=r["cloud"]) for r in o.load(files[-1])
                if r["split"] == "fit"]
        files += [o.data.CLEAN/(r["id"]+".npy") for r in rows]
    else:
        rows = [dict(panel=panel, id=f"{h}_{a}_{s}", cloud="synthetic", peri=h, truth=a/100, sign=s)
                for h in (350, 550, 800) for a in (4, 8, 12) for s in (-1, 0, 1)]
    assert len(rows) == len({r["id"] for r in rows}) == (146 if panel == "dev" else 27)
    o.receipt(dest/"inputs.json", files)
    audit, scores = [], []
    with ProcessPoolExecutor(5) as pool:
        for i, (row, result) in enumerate(zip(rows, pool.map(one, rows)), 1):
            assert row["id"] == result["id"] and len(result["scores"]) == 6
            audit.append({k:v for k,v in result.items() if k != "scores"})
            scores.extend(result["scores"])
            if i%32 == 0:
                o.log(f"S10a {panel} {i} checked.")
    o.save_csv(dest/"audit.csv", audit)
    o.save_csv(dest/"individual.csv", scores)
    o.receipt(dest/"complete.json", [dest/"inputs.json", dest/"individual.csv", dest/"audit.csv",
                                    *[dest/(r["id"]+".json") for r in rows]])
    o.log(f"S10a {panel} {len(scores)} scores verified.")


if __name__ == "__main__":
    main(sys.argv[1])
