import numpy as np
from research.s04_fit import costs
from research.s04_report import metric,compare
from research.s04_score import rtn


def test_s04_objective_and_geometry():
    km = np.arange(8)[None,:]*100.
    obj = costs(km)
    np.testing.assert_allclose(obj["tail"]-obj["control"],km/1000)
    target = np.array([7.e6,0,0,0,7500.,0])
    pred = target[:3]+[1000,-2000,3000]
    np.testing.assert_allclose(rtn(pred,target),[1,-2,3])


def test_s04_paired_resampling():
    x = np.array([[1.,2.,3.],[30.,60.,120.]])
    assert metric(x)[0] == 31.
    draw = np.random.default_rng(2).integers(0,3,(50,2,3))
    point,bounds = compare(x+10,x,draw)
    np.testing.assert_allclose(point,10.)
    np.testing.assert_allclose(bounds,10.)
