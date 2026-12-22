import numpy as np
import pytest
import torch
from research.cloud_panel import DAY,nearest
from research.cloud_benchmark import geometry,errors,summary,PENALTY
from research.cloud_dynamics import initial,secular,refine,decode
from research.native_transfer import propagate


def test_nearest_inclusive_and_tie():
    times = np.array([DAY,2*DAY])
    assert nearest(times,1.5*DAY,.5)==0
    assert nearest(times,1.5*DAY,.25) is None


def test_geometry_is_independent_of_pairing():
    q = np.array([[7000.,0.,0.],[0.,6800.,0.]])
    assert not any(geometry(q[::-1],q).values())
    a = geometry(q+np.array([3,4,0]),q)
    assert a["centroid_km"]==pytest.approx(5)
    assert a["rms_spread_delta_km"]==pytest.approx(0)


def test_failures_remain_in_scores_and_raw_mean():
    q = np.array([[7000.,0.,0.]]*2)
    v = np.array([[0.,7.,0.]]*2)
    ok = np.array([True,False])
    e = errors(5*q,v,ok,q,v)
    stats = summary(e,np.zeros(2),np.ones(2,bool))
    assert stats["failures"]==1 and stats["mean"]==24000
    assert stats["capped_mean"]==PENALTY


def orbit():
    return initial([["1 23246U 91015G   07200.37494994  .01564912 -17338-4  16004-2 0  2419",
                     "2 23246 007.1882 196.1690 1463342 304.5260 042.5172 12.94837920245142"]])


def test_zero_drag_secular_convergence():
    s = orbit()
    s[:,7] = 0
    d = s.new_tensor([30.])
    a,b = secular(s,d,1),secular(s,d,4)
    assert a[2].all()
    torch.testing.assert_close(a[0],b[0])
    torch.testing.assert_close(secular(s,d*0,1)[0],decode(s)[0])
    assert refine(s,d,2,a,b)[2].all()


def test_transfer_default_keeps_eight_steps():
    s = orbit()
    d = s.new_tensor([7.])
    x = s.new_ones((1,34))
    u = s.new_ones((1,8))
    torch.testing.assert_close(propagate(s,d,x,u)[1],propagate(s,d,x,u,steps=8)[1],rtol=0,atol=0)
    with pytest.raises(ValueError):
        propagate(s,d,x,u,steps=0)
