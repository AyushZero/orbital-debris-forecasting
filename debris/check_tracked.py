"""Compare fixed dynamics with catalogue fits and an independent SGP4 code path."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import pymsis
from astropy import units as u
from astropy.coordinates import CartesianRepresentation, EarthLocation, GCRS, ITRS
from astropy.time import Time
from sgp4.earth_gravity import wgs72
from sgp4.io import twoline2rv
from sgp4.propagation import sgp4
import torch

from .model import Hybrid, MU, R
from .environment import drivers, sample
from .prepare import CLEAN, DAY, DATES, RAW, atomic, transform, utc
from .run import context, prefix


def select_track(cloud, index, include_orbit=True):
    ids = sorted((key for key in index if index[key] == cloud),
                 key=lambda key: hashlib.sha256(key.encode()).digest())
    for key in ids:
        track = np.load(CLEAN/f"{key}.npy")
        info = prefix(track)
        if info is None:
            continue
        origin, _ = info
        row = track[origin]
        r = np.linalg.norm(row[1:4])
        a = 1/(2/r-np.sum(row[4:7]**2)/MU)
        if a <= R:
            continue
        orbit = 2*np.pi*np.sqrt(a**3/MU)
        elapsed = track[:,0]-row[0]
        targets = [orbit, DAY, 3*DAY] if include_orbit else [DAY,3*DAY]
        tolerances = [.5*orbit, DAY/4, DAY/4] if include_orbit else [DAY/4,DAY/4]
        nearest = [int(np.argmin(abs(elapsed-t))) for t in targets]
        if len(set(nearest)) != len(targets) or any(j<=origin for j in nearest):
            continue
        if any(abs(elapsed[j]-t)>tol for j,t,tol in zip(nearest,targets,tolerances)):
            continue
        return key, row, track[nearest]
    raise ValueError(f"No eligible three-day diagnostic track for {cloud}")


def independent_state(key, row):
    year = datetime.fromtimestamp(row[0], timezone.utc).year
    path = RAW/f"gp-annual-{year}.csv"
    with path.open(newline="") as stream:
        for tle in csv.DictReader(stream):
            if tle["NORAD_CAT_ID"] != key or abs(utc(tle["EPOCH"])-row[0]) > 1e-6:
                continue
            ref = twoline2rv(tle["TLE_LINE1"][:69], tle["TLE_LINE2"][:69], wgs72)
            r, v = sgp4(ref,0.)
            if ref.error:
                raise ValueError(ref.error_message)
            x = transform([(row[0],*r,*v,ref.bstar)])[0]
            return dict(position_m=float(np.linalg.norm(x[1:4]-row[1:4])),
                        velocity_m_s=float(np.linalg.norm(x[4:7]-row[4:7])))
    raise ValueError(f"Source TLE not found for {key} in {path}")


def atmosphere_check(model, row, env, weather):
    initial = torch.tensor(row[1:7])
    offsets = np.arange(0.,6001.,120.)
    states = np.array([x.tolist() for x in model.propagate(initial,env,.02,offsets,30)])
    times = Time(row[0]+offsets,format="unix",scale="utc")
    rep = CartesianRepresentation(states[:,:3].T*u.m)
    ecef = GCRS(rep,obstime=times).transform_to(ITRS(obstime=times))
    location = EarthLocation.from_geocentric(*ecef.cartesian.xyz)
    inputs = np.array([drivers(weather,e,row[0],"observed")[:3] for e in row[0]+offsets])
    pointwise = pymsis.calculate(times.datetime64, location.lon.deg, location.lat.deg,
        location.height.to_value(u.km),f107s=inputs[:,0],f107as=inputs[:,1],
        aps=np.repeat(inputs[:,2:3],7,axis=1),version=2.0)[:,0]
    altitude = (np.linalg.norm(states[:,:3],axis=1)-R)/1000
    profile = np.array([sample(env,t,torch.tensor(h))[2].item() for t,h in zip(offsets,altitude)])
    relative = states[:,3:]-np.cross([0,0,7.292115e-5],states[:,:3])
    weight = np.sum(relative**2,axis=1)
    cd_area_over_mass = 2.2*.02
    total = lambda rho: float(np.trapezoid(.5*cd_area_over_mass*rho*weight,offsets))
    return dict(pointwise_drag_impulse_m_s=total(pointwise),orbit_average_drag_impulse_m_s=total(profile),
                median_pointwise_over_profile=float(np.median(pointwise/profile)))


@torch.no_grad()
def main(clouds, include_orbit=True):
    output = Path("results")
    index = json.loads((CLEAN/"index.json").read_text())
    weather = {int(k):v for k,v in json.loads((CLEAN/"weather.json").read_text()).items()}
    model = Hybrid("fixed")
    for cloud in clouds:
        key, row, targets = select_track(cloud,index,include_orbit)
        source_check = independent_state(key,row)
        elapsed = (targets[:,0]-row[0]).tolist()
        env = context(weather,row,elapsed[-1],"observed")
        initial = torch.tensor(row[1:7])
        runs = {}
        for step in (60,30,15):
            path = output/f"tracked-{cloud}-{step}s.json"
            if path.exists():
                runs[step] = json.loads(path.read_text())
                if (runs[step]["id"],runs[step]["elapsed_seconds"]) != (key,elapsed):
                    raise ValueError(f"Existing diagnostic belongs to a different track: {path}")
                continue
            began = perf_counter()
            run = dict(id=key,elapsed_seconds=elapsed)
            try:
                states = [x.tolist() for x in model.propagate(initial,env,.02,elapsed,step)]
                errors = np.linalg.norm(np.array(states)[:,:3]-targets[:,1:4],axis=1)
                run.update(states=states,position_error_m=errors.tolist(),status="ok")
            except ArithmeticError as exc:
                run.update(status=str(exc))
            run["runtime_s"] = perf_counter()-began
            atomic(path,run)
            runs[step] = run
        differences = {}
        for high,low in ((60,30),(30,15)):
            if runs[high]["status"] == runs[low]["status"] == "ok":
                a,b = (np.array(runs[step]["states"])[:,:3] for step in (high,low))
                differences[f"{high}-{low}s"] = np.linalg.norm(a-b,axis=1).tolist()
        summary = dict(cloud=cloud,id=key,source_check=source_check,elapsed_seconds=elapsed,
            differences_m=differences,
            runs={step:{k:v for k,v in run.items() if k!="states"} for step,run in runs.items()})
        if runs[60]["status"] == "ok":
            summary["atmosphere_along_first_6000s"] = atmosphere_check(model,row,env,weather)
        atomic(output/f"tracked-{cloud}-summary.json",summary)
        print(json.dumps(summary),flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cloud", nargs="+",choices=list(DATES))
    parser.add_argument("--days-only",action="store_true",help="Require observed one- and three-day labels only")
    args = parser.parse_args()
    main(args.cloud, include_orbit=not args.days_only)
