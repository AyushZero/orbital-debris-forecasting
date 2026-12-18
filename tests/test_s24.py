import numpy as np
import pytest
from scipy.stats import ncx2
from research.encounter import validate, nominal, simulate, disk, plane, flow
from research.encounter_mc import advance, minimum
from research.s24_study import case,grid
from research.s24_edge import half_line


def test_plane_rotation():
    v = np.array([3.,-2.,1.])
    q = plane(v)
    np.testing.assert_allclose(q@q.T,np.eye(2),atol=1e-14)
    np.testing.assert_allclose(q@v,0,atol=1e-14)
    with pytest.raises(ValueError):
        plane(np.zeros(3))


def test_disk():
    x = np.array([.6,.8])
    np.testing.assert_allclose(disk(x,np.eye(2),.5),ncx2.cdf(.25,2,1.),atol=1e-12)
    a = np.array([[.6,-.8],[.8,.6]])
    cov = np.array([[.3,.1],[.1,1.]])
    assert disk(a@x,a@cov@a.T,.5)==pytest.approx(disk(x,cov,.5),abs=1e-12)
    with pytest.raises(ValueError):
        disk(x,np.zeros((2,2)),1.)


@pytest.mark.parametrize("field,value",[
    ("duration_s",0.),("duration_s",301.),("radius_m",-1.),
    ("states",np.zeros((2,6))),("covariance",np.zeros((12,12))),
    ("covariance",np.eye(6)),("covariance",np.eye(12)+np.triu(np.ones((12,12))))])
def test_invalid(field,value):
    data = case()
    data[field] = value
    with pytest.raises(ValueError):
        validate(data)


def test_path_and_minimum():
    states,cov,duration,radius = validate(case())
    for y in states:
        np.testing.assert_allclose(advance(y,171.),flow(y,240.)(171.)[:6],rtol=0,atol=1e-5)
    miss,t = minimum(states.ravel(),120.,duration)
    assert abs(miss-1)<1e-5 and abs(t-103.25)<1e-6


def test_correlation_and_symmetry():
    a = nominal(*validate(case(corr=.8)))
    b = nominal(*validate(case()))
    assert a["plane_probability"]<b["plane_probability"]
    data = case()
    data["states"].reverse()
    assert nominal(*validate(data))["plane_probability"]==pytest.approx(b["plane_probability"])


def test_edge_and_velocity_warnings():
    assert len(dict(grid()))==19
    data = validate(case(.1,.1,0.))
    edge = nominal(*data)
    assert "window_edge" in edge["plane_warnings"]
    assert "velocity_uncertainty" in nominal(*validate(case(.1,.1,sv=.1)))["plane_warnings"]
    exact = half_line(.1,np.sqrt(.245),.5)
    assert exact==pytest.approx(.296888595,abs=1e-8)
    assert exact<edge["plane_probability"]


def test_zero_hits_still_uncertain():
    data = validate(case(miss=10.))
    r = simulate(*data,103.25,500,1)
    assert r["hits"]==0 and r["interval95"][1]>0
    assert simulate(*data,103.25,500,1)==r
    with pytest.raises(ValueError):
        simulate(*data,103.25,0,1)
