import numpy as np
import pandas as pd
import pytest
from research.observed_cloud import moments,cadence,predict,recover
from research.observed_members import classify,DAY
from research.observed_hybrid import extend
from research.observed_breakup import release,scale,impulses,shape,distance,R,MU

def test_bound_only():
    a=R+600
    v=np.sqrt(MU/a)
    p=(np.array([a,0.,0.]),np.array([0.,0.,v]),a,0.,np.pi/2,0.)
    x=release(p,np.array([[0,0,0],[0,0,v],[0,0,-.5*v]]))
    np.testing.assert_allclose(x,[p[2:]],atol=1e-10)
    y=shape(x,p,120.)
    assert distance(y,y)==0

def test_held_family():
    ratios=dict(iridium=300.,cosmos2251=.1,fengyun=.5,cosmos1408=2.)
    assert scale('iridium',ratios)==scale('cosmos2251',ratios)==1.
    ratios['cosmos2251']=300.
    assert scale('iridium',ratios)==1.
    d=pd.DataFrame(dict(family=['both2009']))
    with pytest.raises(ValueError):predict(d,d,[1])

def test_seed():
    np.testing.assert_array_equal(impulses(3,.11,200),impulses(3,.11,200))

def test_cadence():
    assert cadence(-np.arange(1,14),.25)==1
    with pytest.raises(ValueError):cadence([.01],1)
    assert classify([1],0)=='late'
    assert classify([-15*DAY,1],0)=='stale'
    assert classify([-14*DAY,1],0)=='recent'

def test_correlated_weather():
    f=np.ones((1,2,1))
    mu,within,between=moments(f,np.array([[1.,0.],[1.,0.]]))
    assert mu.item()==between.item()==1
    assert within.item()==0
    with pytest.raises(ValueError):moments(f,np.array([[2.],[1.]]))

def test_recovery():
    x=np.array([[[.1],[.2]]])
    v=recover(x,x,np.array([1.,0.]),np.array([.25,.5]))
    assert v['ipw'].item()==pytest.approx(.4)
    assert v['assisted'].item()==pytest.approx(.3)

def test_no_duplicate_or_resurrection():
    primary=dict(ids=['a'],mixed=np.ones((1,1,1)))
    other=dict(ids=['a','b','c'],mixed=np.ones((1,3,1)))
    x,y,absent=extend(['a','b'],primary,other,[.5])
    assert (x.item(),y.item(),absent)==(.5,1.5,['b'])
    with pytest.raises(ValueError):extend(['b'],primary,other)


def test_delayed_entry_no_target_leakage():
    from research.arrival_audit import transfer
    history={'fengyun':20,'both2009':10,'cosmos1408':5}
    outcomes={'both2009':5,'cosmos1408':10}
    assert transfer('fengyun',history,outcomes)==25
    outcomes['fengyun']=100000
    assert transfer('fengyun',history,outcomes)==25
    with pytest.raises(ValueError):transfer('fengyun',{'fengyun':1},outcomes)
