"""Recover synthetic drag products and quantify effective A/m fits on pilot prefixes."""
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar
import torch

from debris.fast_forecast import propagate
from debris.model import Hybrid, MU, R
from debris.prepare import CLEAN, atomic, utc
from debris.run import arcs, context, prefix


def fit(objective, target, low=.002, high=.2):
    def loss(area):
        residual = objective(area)-target
        return np.sum(residual**2)
    optimum = minimize_scalar(loss,bounds=(low,high),method="bounded",
                              options={"xatol":1.e-6})
    return dict(area=float(optimum.x),sum_squared_position_error_m2=float(optimum.fun),
                baseline_sum_squared_position_error_m2=float(loss(.02)),
                hits_bound=bool(min(optimum.x-low,high-optimum.x)<1.e-5))


def trajectory(net, row, env, elapsed, area):
    initial = torch.tensor(row[1:7])
    return np.array([y.numpy()[:3] for y in propagate(net,initial,env,area,elapsed,60.)])


def synthetic(weather):
    origin = utc("2021-12-01T00:00:00")
    model = Hybrid("fixed",{"j2","drag"})
    rng = np.random.default_rng(42)
    fragments = []
    targets = list(range(1200,21601,1200))
    true_scale = 1.4
    areas = [.008,.014,.023,.037,.055]
    for altitude, area in zip((320,390,460,530,600),areas):
        r = R+altitude*1000
        speed = np.sqrt(MU/r)
        row = np.array([origin,r,0,0,0,-.14*speed,np.sqrt(1-.14**2)*speed,0])
        env = context(weather,row,targets[-1],"observed")
        def objective(effective_area):
            return trajectory(model,row,env,targets,effective_area)
        clean = objective(area*true_scale)
        measured = clean+rng.normal(0,1.,clean.shape)
        result = fit(objective,measured)
        fragments.append(dict(altitude_km=altitude,true_area=area,
                              true_product=area*true_scale,**result))
    # Products are held fixed when assigning a global scale and per-fragment A/m.
    products = np.array([f["area"] for f in fragments])
    recovery = [dict(imposed_density_scale=scale, inferred_area=(products/scale).tolist())
                for scale in (.5,.9,1.,1.4,2.3)]
    return dict(true_density_scale=true_scale,position_noise_sd_m=1.,fragments=fragments,
                indistinguishable_decompositions=recovery,
                known_first_area_density_scale=float(products[0]/areas[0]))


def real_prefixes(weather):
    source = Path("results/pilot/cosmos1408/seed0/fixed/manifest.json")
    cohort = json.loads(source.read_text())["test"]
    model = Hybrid("fixed")
    results = {}
    for key in cohort:
        track = np.load(CLEAN/f"{key}.npy")
        info = prefix(track)
        if info is None:
            results[key] = dict(status="short_prefix")
            continue
        count = info[0]+1
        sub = track[:count]
        candidates = list(arcs(sub,0,24))[:8]
        if not candidates:
            results[key] = dict(status="no_eligible_prefix_arcs")
            continue
        pieces = [(sub[i],sub[i+1],sub[i+1,0]-sub[i,0]) for i in candidates]
        environments = [context(weather,start,elapsed,"observed") for start,_,elapsed in pieces]
        target = np.stack([stop[1:4] for _,stop,_ in pieces])
        def objective(area):
            return np.vstack([trajectory(model,start,env,[elapsed],area)
                              for (start,_,elapsed),env in zip(pieces,environments)])
        try:
            result = fit(objective,target)
        except ArithmeticError as exc:
            result = dict(status=str(exc))
        results[key] = dict(arcs=len(pieces),**result)
    return results


@torch.no_grad()
def main():
    p = Path("results")
    weather = {int(k):v for k,v in json.loads((CLEAN/"weather.json").read_text()).items()}
    recovery = synthetic(weather)
    atomic(p/"identifiability-trajectories.json",recovery)
    fits = real_prefixes(weather)
    atomic(p/"pilot-prefix-least-squares.json",fits)
    print(json.dumps(dict(recovery=recovery,fits=fits)))


if __name__ == "__main__":
    main()
