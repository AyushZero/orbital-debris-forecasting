"""Synthetic debris experiment using the project's own orbit equations. SI units."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
import torch
from debris.model import Hybrid, MU, R
from debris.environment import HEIGHTS
from debris.fast_forecast import propagate

TIMES = np.arange(600.,86401.,600.)
PREFIX = 36
OUT = Path("results/simulator-v1")


def breakup(seed, count, rms, mass=100.):
    if count < 2 or not np.isfinite([mass,rms]).all() or mass <= 0 or rms <= 0:
        raise ValueError("Require at least two fragments and positive finite mass and RMS")
    rng = np.random.default_rng(seed)
    masses = mass*rng.dirichlet(np.ones(count)*2)
    kicks = rng.normal(size=(count,3))
    kicks -= np.average(kicks,axis=0,weights=masses)
    kicks *= rms/np.sqrt(np.average((kicks**2).sum(1),weights=masses))
    areas = np.exp(rng.uniform(np.log(.005), np.log(.08), count))
    return masses,kicks,areas


def atmosphere(scale):
    # Synthetic exponential density. No solar or lunar forces are enabled.
    def tensor(x):
        return torch.as_tensor(x,dtype=torch.float64)
    profile = np.log(scale*1e-12)-(HEIGHTS-500)/60
    return (tensor(np.zeros((26,6))),tensor([profile.tolist()]*2),
            tensor([120,120]),tensor(np.zeros(10)),0.)


def initial(kick):
    radius = R+500000.
    v = np.sqrt(MU/radius)
    inc = np.radians(53)
    return torch.tensor([radius,0.,0.,*([0.,v*np.cos(inc),v*np.sin(inc)]+np.asarray(kick))],
                        dtype=torch.float64)


def trajectory(net, env, kick, area, times=TIMES, step=60.):
    return np.array([x[:3].numpy() for x in propagate(net,initial(kick),env,area,times,step)])


def fit(net, env, observations, variable):
    if observations.shape != (PREFIX,3):
        raise ValueError("Supply only the first six hours")
    def unpack(x):
        return x[:3], .02*np.exp(x[3]) if variable else .02
    def residual(x):
        return (trajectory(net,env,*unpack(x),TIMES[:PREFIX])-observations).ravel()
    # Use an absolute finite-difference increment even at zero kick.
    def jac(x):
        d = np.eye(len(x))*1e-5
        return np.array([(residual(x+h)-residual(x-h))/2e-5 for h in d]).T
    bounds = ([-np.inf]*3+[np.log(.1)],[np.inf]*3+[np.log(10.)]) if variable else (-np.inf,np.inf)
    result = least_squares(residual,np.zeros(4 if variable else 3),jac=jac,bounds=bounds,
                           x_scale="jac",max_nfev=60)
    if not result.success:
        raise RuntimeError(result.message)
    return unpack(result.x)


def experiment(seed=7, count=12, rms=10.):
    masses,kicks,areas = breakup(seed,count,rms)
    folder = OUT/f"seed{seed}-n{count}-rms{rms:g}"
    folder.mkdir(parents=True,exist_ok=True)
    net = Hybrid("fixed",forces={"j2","drag"})
    env = atmosphere(1.)
    parent = trajectory(net,env,np.zeros(3),.02)
    rows, tracks = [], []
    for i,(mass,kick,area) in enumerate(zip(masses,kicks,areas)):
        checkpoint = folder/f"fragment-{i}.json"
        if checkpoint.exists():
            saved = json.loads(checkpoint.read_text())
            if saved["version"] != signature():
                raise ValueError("Changed simulator. Preserve old run and use a new output folder.")
        else:
            truth = trajectory(net,env,kick,area)
            fine = trajectory(net,env,kick,area,step=30.)
            obs = fine[:PREFIX]+np.random.default_rng([seed,i,1]).normal(0,10,(PREFIX,3))
            batch = []
            for label,scale,variable in (("fixed",1.,False),("individual",1.,True),
                                         ("thin_air",.8,True)):
                context = atmosphere(scale)
                impulse,ratio = fit(net,context,obs,variable)
                predicted = trajectory(net,context,impulse,ratio)
                error = np.linalg.norm(predicted-fine,axis=1)
                batch.append(dict(fragment=i,model=label,mass_kg=mass,area_m2kg=area,
                    fitted_m2kg=ratio,kick_error_ms=np.linalg.norm(impulse-kick),
                    area_error_pct=100*(ratio/area-1),median_future_m=np.median(error[PREFIX:]),
                    end_m=error[-1],step_difference_m=np.linalg.norm(truth[-1]-fine[-1])))
            saved = dict(version=signature(),rows=batch,kick=kick.tolist(),xyz_m=fine.tolist())
            temp = checkpoint.with_suffix(".tmp")
            temp.write_text(json.dumps(saved,allow_nan=False))
            temp.replace(checkpoint)
        rows.extend(saved["rows"])
        tracks.append(saved["xyz_m"])
    with (folder/"recovery.csv").open("w",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    np.savez(folder/"tracks.npz",xyz_m=tracks,reference_m=parent,seconds=TIMES)
    for label in ("fixed","individual","thin_air"):
        print(label, {k:round(float(np.median([abs(r[k]) for r in rows if r["model"]==label])),5)
                      for k in ("kick_error_ms","area_error_pct","median_future_m","end_m","step_difference_m")})
    return folder


def signature():
    import hashlib
    return hashlib.sha256(b"".join(p.read_bytes() for p in
        (Path(__file__),Path("debris/model.py"),Path("debris/fast_forecast.py"),
         Path("debris/environment.py")))).hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed",type=int,default=7)
    parser.add_argument("--count",type=int,default=12)
    parser.add_argument("--rms",type=float,default=10.)
    print(experiment(**vars(parser.parse_args())))
