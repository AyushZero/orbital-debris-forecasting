"""Run a bounded, repeatable step-refinement fixture using the downloaded GFZ weather."""
from pathlib import Path
from time import perf_counter
import numpy as np
import torch
from .prepare import RAW, atomic, utc, weather, DAY
from .model import Hybrid, R
from .environment import environment, drivers, sample
import pymsis
from astropy.coordinates import GCRS, ITRS, EarthLocation, CartesianRepresentation
from astropy.time import Time
from astropy import units as u


def main():
    output = Path("results")
    origin = utc("2021-12-01T00:00:00")
    x = torch.tensor([6800000.,0.,0.,0.,-1000.,7600.],dtype=torch.float64)
    weather_days = weather(RAW/"gfz.txt")
    inc = np.arccos(-1000/np.hypot(1000,7600))
    stops = [6000,DAY,3*DAY]
    env = environment(weather_days,origin,stops[-1],inc,"observed")
    net = Hybrid("fixed")
    rows = {}
    with torch.no_grad():
        for step in (60,30,15):
            began = perf_counter()
            states = list(net.propagate(x,env,.02,stops,step))
            rows[step] = dict(seconds=perf_counter()-began,
                              states=[y.tolist() for y in states])
            atomic(output/f"physics-fixture-{step}s.json",rows[step])
        offsets = list(range(0,6001,120))
        points = np.stack([y.numpy()[:3] for y in net.propagate(x,env,.02,offsets,30)])
    times = Time(origin+np.array(offsets),format="unix",scale="utc")
    pos = GCRS(CartesianRepresentation(points.T*u.m),obstime=times).transform_to(ITRS(obstime=times))
    loc = EarthLocation.from_geocentric(*pos.cartesian.xyz)
    flux, avg, ap, *_ = drivers(weather_days,origin,origin,"observed")
    local = pymsis.calculate(times.datetime64,loc.lon.deg,loc.lat.deg,loc.height.to_value(u.km),
                            f107s=np.full(len(times),flux),f107as=np.full(len(times),avg),
                            aps=np.full((len(times),7),ap),version=2.0)[:,0]
    prof = np.array([sample(env,t,torch.tensor((np.linalg.norm(p)-R)/1000))[2].item()
                     for t,p in zip(offsets,points)])
    ratios = local/prof
    differences = {}
    for high, low in ((60,30),(30,15)):
        a,b = (np.array(rows[step]["states"])[:,:3] for step in (high,low))
        differences[f"{high}-{low}s"] = np.linalg.norm(a-b,axis=1).tolist()
    summary = dict(horizon_seconds=stops, step_position_difference_m=differences,
                   runtime_s={str(step):row["seconds"] for step,row in rows.items()},
                   pointwise_over_profile_rho=dict(min=float(min(ratios)),max=float(max(ratios)),
                       median=float(np.median(ratios)),mean=float(np.mean(ratios))))
    atomic(output/"physics-fixture-summary.json",summary)
    print(summary)


if __name__ == "__main__":
    main()
