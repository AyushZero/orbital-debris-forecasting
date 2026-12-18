import json
from pathlib import Path

import numpy as np
import pytest
from research.propagation import history, perturb, run, learned
from research.s25_report import decision
from research.s25_weighted import AREA, PANELS, o, weighted


def example():
    return json.loads(Path("examples/orbit.json").read_text())


def test_weights_and_large_residual():
    J = np.zeros((12,3))
    J[:,0] = 1
    b = np.zeros(12)
    b[0] = 30000.
    t = np.arange(12)*o.DAY
    control,_ = weighted(J,b,t,"coupled")
    np.testing.assert_allclose(control,o.solve(J,b,AREA,[0,1,2]))
    robust,n = weighted(J,b,t,"robust")
    assert n==1 and abs(robust[0])<abs(control[0])
    assert abs(weighted(J,b,t,"recent")[0][0])<abs(control[0])


def test_decision_requires_all_checks():
    stats = {(p,m):dict(mean=2,p90=4,failed=0) for p in PANELS for m in ("both","coupled")}
    assert decision(stats,-1)["change_default"]
    assert not decision(stats,0)["change_default"]
    stats["full","both"]["p90"] += .1
    assert not decision(stats,-1)["change_default"]


def test_log_density_preserves_marginals():
    z = np.random.default_rng(2525).normal(size=(20000,4))
    a,b = perturb(z,0),perturb(z,.5)
    np.testing.assert_array_equal(a[:,0],b[:,0])
    assert np.exp(b).mean()==pytest.approx(1,abs=.004)
    assert np.corrcoef(b.T)[1,2]==pytest.approx(.5,abs=.02)


def test_bad_inputs():
    d = example()
    with pytest.raises(ValueError):
        history(dict(d,tle=d["tle"][::-1]))
    with pytest.raises(ValueError):
        history(dict(d,weather_constant=[0]*10))
    with pytest.raises(ValueError):
        run(dict(d,days=[3,1]))
    with pytest.raises(ValueError):
        run(d,1)


def test_sparse_fallback_and_bundle():
    d = example()
    sample = run(dict(d,days=[1],tle=d["tle"][:3]))
    assert sample["fit"]=="sparse" and sample["guarded_s13"]==sample["coupled"]
    _,sats,w = history(d)
    p = learned(sats,w,[1474.0796574255712,14.145514519972735,.008])
    assert p[2]==pytest.approx(.0154130262,abs=1e-6)
