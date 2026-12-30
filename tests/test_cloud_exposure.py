import numpy as np
import pytest
from research.cloud_exposure import (R,MU,period,counts,ellipse,swept,segment,exposure,
                                     mixed_exposure,probes)
from research.exposure_forecast import forecast
from research.exposure_synthetic import controls,circular
from research.exposure_audit import conditional_rank


def test_controlled_phase():
    controls()


def test_both_endpoints_outside():
    assert segment(400.,-200.,100.,1.)==pytest.approx(.1)
    assert segment(400.,-200.,101.,1.)==0.
    assert segment(0.,0.,.25,1.)==1.
    assert segment(0.,0.,2.,1.)==0.
    t=np.array([-2.,0.,2.])
    y=np.zeros((1,3,3))
    y[0,:,0]=[-2,0,2]
    got=swept(t,y,np.zeros((3,3)),np.array([.5,1.,3.]),1.)
    np.testing.assert_allclose(got,[[.5,1,1]])


def test_eccentric_time_weight():
    a=7600.
    e=.08
    q=a*(1-e)
    state=np.array([[q,0,0,0,np.sqrt(MU*(1+e)/q),0]])
    positions,weights=ellipse(state,1024)
    np.testing.assert_allclose(weights.sum(1),1.)
    np.testing.assert_allclose((positions*weights[:,:,None]).sum(1),[[-1.5*a*e,0.,0.]],atol=1e-9)
    with pytest.raises(ValueError):
        ellipse(2*state,64)


def test_mixed_independent_quadrature():
    # Cross-inclination circular orbits. Integrate explicitly over two angular coordinates.
    t=np.arange(2048)*2*np.pi/2048
    r=R+550
    state=np.array([[r,0,0,0,np.sqrt(MU/r),0]])
    d2=2*r*r*(1-np.cos(t)[:,None]*np.cos(t))
    brute=(d2<300**2).mean()
    value=mixed_exposure(state,[[550,90,0,0]],[300],2048)
    assert abs(value.item()-brute)<6e-6


def test_scenario_weights_and_mask():
    probe=[[550,53,0,0]]
    s=circular(np.array([0.]),probe*3)[0]
    s[2]=np.nan
    result=forecast(['a','b','c'],s,targets=probe,radii=[150],valid=[True,True,False],
                    survival=[[1.,0.],[0.,.5],[.2,.8]])
    np.testing.assert_array_equal(result['excluded'],['c'])
    np.testing.assert_allclose(result['excluded_survival_mass'],[.2,.8])
    np.testing.assert_allclose(result['weighted_count'],.375*result['geometric_count'])
    np.testing.assert_allclose(result['weighted_fragment_seconds'],period(550)*result['weighted_count'])
    with pytest.raises(ValueError):
        forecast(['a','b','c'],s,targets=probe)
    with pytest.raises(ValueError):
        forecast(['a','a'],s[:2],targets=probe)
    with pytest.raises(ValueError):
        forecast(['a','b'],s[:2],targets=probe,survival=[1.,2.])


def test_full_orbit_and_grid_limits():
    t=np.array([-10.,0.,10.])
    x=circular(t,[[550,53,0,0]])
    assert probes().shape==(192,4)
    with pytest.raises(ValueError):
        exposure(t,x)
    with pytest.raises(ValueError):
        mixed_exposure(x[0],radii=[10.,5.])
    with pytest.raises(ValueError):
        counts(np.zeros((1,4,3)),np.ones(3))


def test_altitude_rank_control():
    x=np.arange(6.)
    y=np.array([2,1,0,5,4,3])
    assert conditional_rank(x,y,np.repeat([1,2],3))==pytest.approx(-1.)
