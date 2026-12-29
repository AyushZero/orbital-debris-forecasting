import numpy as np
import pytest
import torch
from research.geometry_drag import integrate,readout,R
from research.cloud_memory import K,moments


def fixture():
    axis=1+440/R
    s=np.array([[1.4,.1,.002,.9,.8,K/axis**1.5,axis,.0001]])
    z=np.array([[2.e-5,1.e-5,15.]])
    days=np.array([[.4,4.,30.,90.]])
    cos=np.cos((np.arange(12)+.5)*np.pi/12)
    log=np.tile(np.linspace(-20.,-40.,41),(100,1))
    return [s,z,days,np.array([.6]),np.array([0]),log,cos,np.array([.00001])]


def test_frozen_log_axis_and_kepler():
    args=fixture()
    y=integrate(*args,feedback=False,substeps=4)
    d=torch.from_numpy(args[2][0])
    loss,_=moments(torch.tensor(args[1]).expand(len(d),3),d)
    np.testing.assert_allclose(y[0,:,0],2*loss,rtol=1e-9)
    q,_,_,ok=readout(torch.tensor(args[0]).expand(len(d),8),d.numpy(),y[0])
    assert ok.all()
    torch.testing.assert_close(q[:,5]*q[:,6]**1.5,torch.full_like(d,K))


def test_no_drag_limit():
    args=fixture()
    args[1][0,:2]=0.
    y=integrate(*args)
    np.testing.assert_allclose(y[0],np.tile([0,.002,0,0],(4,1)),atol=1e-12)


def test_circular_constant_rate_phase_integral():
    args=fixture()
    args[0][0,2]=0.
    c=1e-5
    args[1][0,:2]=c
    y=integrate(*args,feedback=False)
    t=args[2][0]
    np.testing.assert_allclose(y[0,:,2],np.expm1(3*c*t)/(3*c)-t,atol=1e-12)
    assert (y[0,:,1]==0).all()


def test_future_and_query_independence():
    a=fixture()
    y=integrate(*a)
    a[5][91:]+=3.
    a[2]=np.array([[90.]])
    np.testing.assert_array_equal(y[:,-1],integrate(*a)[:,0])
    a[5]+=1.
    np.testing.assert_allclose(y[:,-1],integrate(*a)[:,0],atol=1e-12)


def test_terminal_feedback():
    a=fixture()
    a[1][0,:2]=.0002
    q=integrate(*a)
    assert np.isfinite(q[0,0]).all() and np.isnan(q[0,-1]).all()
    assert np.all(np.diff(np.isfinite(q[0,:,0]).astype(int))<=0)
    assert q[0,1,0]>integrate(*a,feedback=False)[0,1,0]


def test_domain_guards():
    a=fixture()
    with pytest.raises(ValueError):integrate(*a,substeps=0)
    a[2][0,-1]=100.
    with pytest.raises(ValueError):integrate(*a)
    a[2][0,-1]=1.
    with pytest.raises(ValueError):integrate(*a)
    a[2][0,-1]=np.nan
    with pytest.raises(ValueError):integrate(*a)
