"""Run prefix-only propagation with no catalogue archive or training directory."""
import argparse
import json
from pathlib import Path

import numpy as np
import torch
from sgp4.api import Satrec
from sgp4.conveniences import sat_epoch_datetime
from sgp4.io import verify_checksum

from debris.model import Hybrid
from debris.prepare import transform, DAY
from research.area2_data import features
from research.s12_model import Encoder, physical
from research.s16_train import normalize
from research.s19_replay import drift
from research.s25_weighted import estimate, AREA, o

BUNDLE = Path(__file__).resolve().parents[1]/"examples"/"s13_inference.json"


def history(data):
    sats, rows = {}, []
    for a,b in data["tle"]:
        if (len(a)!=69 or len(b)!=69 or not a.startswith("1 ") or not b.startswith("2 ")
                or a[2:7]!=b[2:7] or not (a[-1]+b[-1]).isdigit()):
            raise ValueError("Expected two matching 69-character TLE lines with checksums")
        verify_checksum(a,b)
        s = Satrec.twoline2rv(a,b)
        t = sat_epoch_datetime(s).timestamp()
        err,r,v = s.sgp4(s.jdsatepoch,s.jdsatepochF)
        if err or (rows and t<=rows[-1][0]):
            raise ValueError("Invalid epoch state or unordered epochs")
        sats[t] = s
        rows.append([t,*r,*v,s.bstar])
    if len(rows)<3 or len({s.satnum for s in sats.values()})!=1 or rows[-1][0]-rows[0][0]>14*DAY:
        raise ValueError("Use at least three epochs for one object spanning at most 14 days")
    x = transform(rows)
    alt = (np.linalg.norm(x[:,1:4],axis=1)-o.R)/1000
    if not np.isfinite(x).all() or np.any((alt<120)|(alt>2100)):
        raise ValueError("Expected finite low orbit observations at 120 to 2100 km")
    w = np.asarray(data["weather_constant"],float)
    if (w.shape!=(10,) or not np.isfinite(w).all() or w[0]<=0 or min(w)<0 or max(w[2:])>9):
        raise ValueError("Supply positive F10.7, nonnegative Ap and eight Kp values in [0,9]")
    weather = {d:w for d in range(int(x[0,0]//DAY)-81,int(x[-1,0]//DAY))}
    return x,sats,weather


@torch.no_grad()
def learned(sats,weather,p):
    f = features(sats,weather)
    f["context"] += [*p,1]
    bundle = json.loads(BUNDLE.read_text())
    inputs = normalize([f],bundle["norm"])
    estimates = []
    for seed in ("12","13"):
        network = Encoder("joint").eval()
        network.load_state_dict({k:torch.tensor(v,dtype=torch.double)
                                 for k,v in bundle[seed].items()})
        estimates.append(physical(np.asarray(p),network(*inputs).numpy()[0]))
    return np.mean(estimates,axis=0)


def perturb(z,rho):
    # Stationary lognormal daily density factors with unit arithmetic mean.
    u = z.copy()
    for j in range(1,z.shape[1]):
        u[:,j] = rho*u[:,j-1]+np.sqrt(1-rho**2)*z[:,j]
    return .2*u-.02


def sensitivity(y,area,env,times,nominal,n):
    z = np.random.default_rng(2525).normal(size=(n,len(env[1])))
    out = {}
    for rho in (0.,.5):
        samples = [[] for _ in times]
        for offsets in perturb(z,rho):
            scenario = (env[0],env[1]+offsets[:,None],*env[2:])
            for j,(state,err) in enumerate(drift(y.copy(),area,scenario,60.,times)):
                if err or j>=len(nominal):
                    break
                samples[j].append(o.rtn(state,nominal[j]))
        rows = []
        for t,draws in zip(times,samples):
            row = dict(day=int(t/DAY),valid=len(draws),unavailable=n-len(draws))
            if len(draws)>1:
                row.update(along_sd_km=np.std(np.asarray(draws)[:,1],ddof=1),
                           distance_p90_km=np.percentile(np.linalg.norm(draws,axis=1),90))
            rows.append(row)
        out[str(rho)] = rows
    return out


def run(data,n=0):
    days = data["days"]
    if (not days or any(type(d)!=int or not 1<=d<=30 for d in days)
            or days!=sorted(set(days)) or (n!=0 and not 2<=n<=1024)):
        raise ValueError("Use increasing integer days 1 to 30 and zero or 2 to 1024 draws")
    x,sats,weather = history(data)
    times = np.array(days,dtype=float)*DAY
    net = Hybrid("fixed").eval()
    status,params,_ = estimate(x,net,weather)
    shift,dp,ratio,_ = params["coupled"]
    p = [shift,dp,ratio*AREA]
    env,_ = o.inputs(net,o.context(weather,x[-1],times[-1],"persistence"))
    out = dict(origin_utc=sat_epoch_datetime(sats[x[-1,0]]).isoformat(),
               frame="GCRS",fit=status,weather_constant=data["weather_constant"],
               default="coupled",research_only=True)
    out["coupled_bounds_hit"] = [
        key for key,value,bounds in zip(("phase","dp","area"),p,
                                       ((-3000,3000),(-60,60),(.008,.2)))
        if np.isclose(value,bounds,rtol=1e-9,atol=1e-10).any()]
    for name,values in (("coupled",p),("guarded_s13",learned(sats,weather,p) if status=="ok" else p)):
        shift,dp,area = values
        initial = x[-1,1:7]
        if shift or dp:
            initial = o.adjust(initial,shift,dp)
        y = o.elements(torch.tensor(initial)).numpy()
        states,nominal = [],[]
        failure = None
        for day,(state,failure) in zip(days,drift(y.copy(),area,env,60.,times)):
            if failure:
                break
            nominal.append(state)
            states.append(dict(day=day,position_m=state[:3].tolist(),velocity_m_s=state[3:].tolist()))
        out[name] = dict(phase_m=shift,dp_m=dp,effective_area_m2_kg=area,
                         states=states,domain_exit=failure,unavailable_days=days[len(states):])
        if n and name=="coupled":
            out["density_sensitivity"] = dict(draws=n,seed=2525,log_sd=.2,
                by_daily_correlation=sensitivity(y,area,env,times,nominal,n))
    return out


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    parser.add_argument("--sensitivity",type=int,default=0)
    args = parser.parse_args()
    torch.set_num_threads(1)
    data = json.loads(args.input.read_text(encoding="utf-8-sig"))
    print(json.dumps(run(data,args.sensitivity),indent=2,allow_nan=False))
