"""Frozen S24 encounter and covariance sensitivity grid."""
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar
from scipy.stats import ncx2
from research.s06_encounter import ROOT as OLD, circular,R,MU
from research.s18_train import o,seal
from research import encounter as model
from research.encounter_mc import advance,minimum

ROOT = Path("results/s24-v1")
N = 65536
SEED = 2424


def case(angle=30.,miss=1.,crossing=103.25,sd=.35,sv=.003,corr=0.,radius=.5):
    y = [circular(R+500000.,0.,crossing).tolist(),
         circular(R+500000.+miss,np.deg2rad(angle),crossing).tolist()]
    C = np.diag([sd**2]*3+[sv**2]*3)
    cov = np.block([[C,corr*C],[corr*C,C]])
    return dict(states=y,covariance=cov.tolist(),duration_s=240.,radius_m=radius)


def grid():
    for a in (.1,30.,90.):
        for m in (.1,1.,10.):
            yield f"base_{a}_{m}",case(a,m)
    for rho in (.8,-.8):
        yield f"corr_{rho}",case(corr=rho)
    for s in (.25,2.,10.):
        yield f"scale_{s}",case(sd=.35*s,sv=.003*s)
    yield "low_velocity_sd",case(sv=.00003)
    for r in (.25,1.):
        yield f"radius_{r}",case(radius=r)
    yield "edge",case(.1,.1,crossing=0.)
    yield "velocity",case(.1,.1,sv=.1)


def verify_numerics():
    checks = []
    for sigma in (.1,.5,2.,10.):
        for miss in (0.,.1,1.,10.):
            p = model.disk(np.array([miss,0.]),np.eye(2)*sigma**2,.5)
            ref = ncx2.cdf((.5/sigma)**2,2,(miss/sigma)**2)
            assert abs(p-ref)<1e-9
            checks.append(dict(test="disk",case=f"{sigma}_{miss}",error=abs(p-ref)))
    states,cov,duration,_ = model.validate(case())
    for i,y in enumerate(states):
        d = model.flow(y,duration)(103.25)[6:].reshape(6,6)
        h = np.array([1.]*3+[.01]*3)
        J = np.column_stack([(advance(y+v,103.25)-advance(y-v,103.25))/(2*s)
                             for v,s in zip(np.diag(h),h)])
        err = np.max(abs(d-J))
        assert err<1e-5
        checks.append(dict(test="transition",case=str(i),error=err))
    for label,inputs in grid():
        if label not in ("base_0.1_0.1","base_30.0_1.0","base_90.0_10.0","edge","velocity"):
            continue
        states,cov,duration,_ = model.validate(inputs)
        draws = np.random.default_rng(SEED).normal(size=(4,12))@np.linalg.cholesky(cov).T
        for j,z in enumerate(draws+states.ravel()):
            def rhs(t,y):
                a,b = y[:3],y[6:9]
                return np.r_[y[3:6],-MU*a/np.linalg.norm(a)**3,y[9:],-MU*b/np.linalg.norm(b)**3]
            sol = solve_ivp(rhs,(0,duration),z,dense_output=True,rtol=1e-12,atol=1e-12,
                            max_step=10.,method="DOP853")
            assert sol.success
            def sep(t):
                y = sol.sol(t)
                return np.linalg.norm(y[:3]-y[6:9])
            opt = minimize_scalar(sep,bounds=(0,duration),method="bounded",options={"xatol":1e-11})
            assert opt.success
            ref = min(opt.fun,sep(0.),sep(duration))
            value,t = minimum(z,0. if label=="edge" else 103.25,duration)
            err = abs(value-ref)
            assert err<.001
            checks.append(dict(test="range",case=f"{label}_{j}",error=err))
    return checks


def main():
    ROOT.mkdir(exist_ok=True)
    paths = [OLD/"inputs.json",OLD/"complete.json"]
    for p in paths:
        o.g.verify(p)
    seal(ROOT/"inputs.json",paths+[Path(__file__),Path(model.__file__),Path("research/encounter_mc.py"),
                                   Path("S24_PROTOCOL.md")])
    plans = dict(grid())
    path = ROOT/"scenarios.json"
    if path.exists():
        assert o.read(path)==plans
    else:
        o.atomic(path,plans)
    seal(ROOT/"locked.json",[ROOT/"inputs.json",path])
    checks = verify_numerics()
    o.save_csv(ROOT/"checks.csv",checks)
    prior = {(float(r["angle"]),float(r["offset_m"])):r for r in o.load(OLD/"encounters.csv")
             if float(r["crossing"])==103.25}
    rows = []
    for name,data in plans.items():
        file = ROOT/(name+".json")
        receipt = file.with_suffix(".sha.json")
        if receipt.exists():
            o.g.verify(receipt)
            result = o.read(file)
        else:
            result = model.analyze(data,N,SEED)
            o.atomic(file,result)
            o.receipt(receipt,[ROOT/"locked.json",file])
        if name.startswith("base_"):
            ref = prior[tuple(map(float,name.split("_")[1:]))]
            assert abs(result["tca_s"]-float(ref["tca_s"]))<.0001
            assert abs(result["miss_m"]-float(ref["range_m"]))<.001
        mc = result["finite_window"]
        p = result["plane_probability"]
        gap = abs(p-mc["probability"])
        limit = 5*np.sqrt(p*(1-p)/N)+.0001
        rows.append(dict(case=name,tca_s=result["tca_s"],miss_m=result["miss_m"],
            speed=result["speed_m_s"],timing_sd=result["timing_sd_s"],v_ratio=result["velocity_sd_ratio"],
            plane=p,mc=mc["probability"],lo=mc["interval95"][0],hi=mc["interval95"][1],
            hits=mc["hits"],edges=mc["edge_minima"],failures=mc["failures"],gap=gap,
            flagged=int(gap>limit),warnings=" ".join(result["plane_warnings"])))
        print(name,mc["hits"],mc["edge_minima"],flush=True)
    assert len(rows)==19
    o.save_csv(ROOT/"summary.csv",rows)
    decision = dict(baseline_flags=sum(r["flagged"] for r in rows if r["case"].startswith("base_")),
                    cases=len(rows),samples=N*len(rows),checks=len(checks))
    o.atomic(ROOT/"decision.json",decision)
    seal(ROOT/"complete.json",[ROOT/"locked.json",ROOT/"checks.csv",ROOT/"summary.csv",
                              ROOT/"decision.json",*ROOT.glob("*.sha.json")])
    o.log(f"S24a sealed {len(rows)} scenarios. Baseline flags {decision['baseline_flags']}.")


if __name__=="__main__":
    main()
