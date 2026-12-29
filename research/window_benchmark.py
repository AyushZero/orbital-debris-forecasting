"""Reproducible development benchmark. Only controlled Cartesian fixtures."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import platform
from time import perf_counter
import numpy as np
import scipy
import numba
from scipy.optimize import brentq
from research.encounter import validate, simulate, flow
from research.encounter_mc import minimum
from research.s06_encounter import circular
from research.window_risk import analyze, corrected_interval, exact_interval
from debris.model import R


def cases():
    base,edge = (json.loads(Path('examples/'+name+'.json').read_text())
                 for name in ('encounter','encounter_edge'))
    c = np.array(base['covariance'])
    cross = .7*np.linalg.cholesky(c[:6,:6])@np.linalg.cholesky(c[6:,6:]).T
    c[:6,6:],c[6:,:6] = cross,cross.T
    def crossing(degrees,miss,epoch):
        return [circular(R+500000.,0.,epoch).tolist(),
                circular(R+500000.+miss,np.deg2rad(degrees),epoch).tolist()]
    tilted = np.array(edge['covariance'])
    for i in (0,6):
        tilted[i,i+2]=tilted[i+2,i]=.8*tilted[i,i]
    fast_noise = np.array(edge['covariance'])
    for i in (3,4,5,9,10,11):
        fast_noise[i,i]=.2**2
    return {
        'encounter':base,
        'correlated':dict(base,covariance=c.tolist()),
        'encounter_edge':edge,
        'final_edge':dict(base,states=crossing(.1,.1,240.)),
        'outside':dict(base,states=crossing(.1,.1,-.10)),
        'oblique':dict(edge,covariance=tilted.tolist(),states=crossing(.1,.4,.02)),
        'rare':dict(base,states=crossing(30.,3.,103.25)),
        'velocity_stress':dict(edge,covariance=fast_noise.tolist())}


def audit(data,t):
    # Independent integration, slope bracketing and both endpoints on perturbed draws.
    states,cov,T,_ = validate(data)
    draws = np.random.default_rng(831).multivariate_normal(states.ravel(),cov,size=6)
    error=[]
    for pair in draws:
        a,b = [flow(y,T) for y in pair.reshape(2,6)]
        def state(x):
            return b(x)[:6]-a(x)[:6]
        def slope(x):
            r=state(x)
            return r[:3]@r[3:]
        grid=np.linspace(0,T,49)
        roots=[brentq(slope,x,y,xtol=1e-12) for x,y in zip(grid,grid[1:]) if slope(x)<0<slope(y)]
        distance,when=min((np.linalg.norm(state(u)[:3]),u) for u in [*grid,*roots])
        m,u=minimum(pair,t,T)
        error.append([abs(m-distance),abs(u-when)])
    mm,dt=np.max(error,axis=0)
    return dict(draws=len(draws),max_m=mm,max_s=dt,passed=bool(mm<1e-4 and dt<1e-5))


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    inputs=cases()
    (out/'inputs.json').write_text(json.dumps(inputs,indent=2))
    paths=['research/'+n+'.py' for n in ('window_risk','window_benchmark','encounter','encounter_mc','s06_encounter')]
    paths+=['debris/model.py','examples/encounter.json','examples/encounter_edge.json','results/r5-v1/controlled.json']
    legacy=json.loads(Path(paths[-1]).read_text())
    receipt=dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                 numba=numba.__version__,sha256={p:sha256(Path(p).read_bytes()).hexdigest() for p in paths})
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2))
    analyze(inputs['encounter'],16,202)  # JIT warm-up
    results={}
    for i,(name,data) in enumerate(inputs.items()):
        args=validate(data)
        start=perf_counter()
        r=analyze(data,32768,514+i)
        dt=perf_counter()-start
        t=r['nominal']['tca_s']
        if name in legacy:
            old=legacy[name]['finite_window']
            check=simulate(*args,t,old['samples'],old['seed'])
            r['old_hits_match']=check['hits']==old['hits']
        r['minimum_check']=audit(data,t)
        start=perf_counter()
        ref=simulate(*args,t,262144,8040+i)
        ref_time=perf_counter()-start
        # One family of two intervals per case. No assumption of independence.
        alpha=.05/(len(inputs)*2)
        lo,hi=corrected_interval(r['control']['probability'],r['actual_only'],r['linear_only'],r['samples'],alpha)
        a,b=exact_interval(ref['hits'],ref['samples'],alpha)
        r.update(reference=ref,paired_s=dt,reference_s=ref_time,
                 simultaneous_corrected=[lo,hi],simultaneous_reference=[a,b],
                 conflict=bool(hi<a or b<lo),
                 control_in_reference=bool(a<=r['control']['probability']<=b),
                 width_ratio=float(np.ptp(r['direct_interval'])/np.ptp(r['corrected_interval'])))
        results[name]=r
        (out/(name+'.json')).write_text(json.dumps(r,indent=2,allow_nan=False))
        print(name, 'plane/control/paired/reference',
              *(f'{p:.8g}' for p in [r['nominal']['plane_probability'],r['control']['probability'],r['corrected'],ref['probability']]),
              'discordant',r['actual_only'],r['linear_only'],'width ratio',round(r['width_ratio'],2),
              'conflict',r['conflict'],'audit',r['minimum_check']['passed'],flush=True)
    edge=results['encounter_edge']
    truth=edge['reference']['probability']
    reduction=1-abs(edge['corrected']-truth)/abs(edge['nominal']['plane_probability']-truth)
    gates=dict(edge_discrepancy_reduction=reduction,edge_gate=reduction>=.9,
               reference_gate=not any(r['conflict'] for r in results.values()),
               replay_gate=all(results[n]['old_hits_match'] for n in legacy),
               width_gate=all(results[n]['width_ratio']>=2 for n in legacy),
               minimum_gate=all(r['minimum_check']['passed'] for r in results.values()))
    (out/'gates.json').write_text(json.dumps(gates,indent=2))
    print(gates)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    run(p.parse_args().out)
