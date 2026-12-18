"""Independent check on the S24 start-of-window discrepancy."""
from pathlib import Path
import numpy as np
from scipy.stats import ncx2
from research.s24_study import ROOT,N,SEED,model,o,seal

OUT = ROOT/"edge-check"


def half_line(miss,sigma,radius):
    """Isotropic Gaussian position, deterministic tangent velocity, t>=0."""
    if not np.isfinite([miss,sigma,radius]).all() or min(sigma,radius)<=0 or miss<0:
        raise ValueError("Use nonnegative miss and positive radius and sigma")
    x,lam = (radius/sigma)**2,(miss/sigma)**2
    return float(.5*(ncx2.cdf(x,2,lam)+ncx2.cdf(x,3,lam)))


def main():
    OUT.mkdir(exist_ok=True)
    paths = [ROOT/"inputs.json",ROOT/"locked.json",ROOT/"complete.json",ROOT/"edge.sha.json"]
    for path in paths:
        o.g.verify(path)
    seal(OUT/"inputs.json",paths+[Path(__file__)])
    states,cov,duration,radius = model.validate(o.read(ROOT/"scenarios.json")["edge"])
    delta = states[1]-states[0]
    v = delta[3:]
    D = np.hstack([-np.eye(6),np.eye(6)])
    C = (D@cov@D.T)[:3,:3]
    assert abs(delta[:3]@v)<1e-10
    np.testing.assert_allclose(C,C[0,0]*np.eye(3))
    sigma = np.sqrt(C[0,0])
    exact = half_line(np.linalg.norm(delta[:3]),sigma,radius)
    rng = np.random.default_rng(SEED)
    z = rng.normal(size=(N,12))@np.linalg.cholesky(cov).T
    r = delta[:3]+z[:,6:9]-z[:,:3]
    t = np.maximum(0.,-(r@v)/(v@v))
    assert t.max()<duration
    linear = np.mean(np.linalg.norm(r+t[:,None]*v,axis=1)<=radius)
    edge = o.read(ROOT/"edge.json")
    mc = edge["finite_window"]
    result = dict(half_line=exact,linear_mc=linear,two_body_mc=mc["probability"],
                  plane=edge["plane_probability"],max_linear_t=t.max(),
                  within_interval=bool(mc["interval95"][0]<=exact<=mc["interval95"][1]))
    assert abs(exact-linear)<5*np.sqrt(exact*(1-exact)/N)+.0001
    o.atomic(OUT/"result.json",result)
    seal(OUT/"complete.json",[OUT/"inputs.json",OUT/"result.json"])
    o.log(f"S24b edge check. Half-line {exact:.6f}, finite window {mc['probability']:.6f}.")
    print(result)


if __name__=="__main__":
    main()
