"""Effective sustained drag and catalogue survival checks."""
from itertools import product
import numpy as np
import pandas as pd
import pytest
from scipy.special import ndtr
from research.survival_model import GRID,UNIT,calibrate,exit_probability
from research.survival_grid import thresholds
from research.survival_summary import paired_bounds
from research.geometry_drag import R
from research.cloud_memory import K


def test_discrete_distribution():
    cuts=np.arange(len(GRID)+1)
    for stride in (1,2):
        p=exit_probability(cuts,0.,.5,stride)
        assert p[0]==1 and p[-1]==0 and (np.diff(p)<=0).all()
        np.testing.assert_allclose(p,1-p[::-1],atol=1e-15)
        np.testing.assert_array_equal(exit_probability(cuts,0.,0.,stride),cuts<=UNIT)
        assert exit_probability(UNIT+1,0.,.5,stride)==pytest.approx(ndtr(-stride/8))
    with pytest.raises(ValueError):exit_probability(-1,0,1)


def test_censoring_sharp_paired_bounds():
    y=np.array([1,-1,0,-1])
    p=np.array([.8,.9,.3,.2])
    b=np.array([1.,0.,0.,1.])
    brute=[]
    for a,c in product([0,1],repeat=2):
        q=np.array([1,a,0,c])
        brute.append(np.mean((p-q)**2-(b-q)**2))
    np.testing.assert_allclose(paired_bounds(y,p,b),[min(brute),max(brute)])


def test_fit_known_only_and_synthetic_recovery():
    frames=[]
    for i,k in enumerate(range(8,42,2)):
        n=250
        p=exit_probability(k,.25,.6)
        frames.append(pd.DataFrame(dict(cut=k,status=np.arange(n)<round(n*p),row=np.arange(n),
                                       family='a' if i%2 else 'b',h=180)))
    df=pd.concat(frames,ignore_index=True)
    df['status']=df.status.astype(int)
    fitted=calibrate(df)
    np.testing.assert_allclose(fitted['survival'],[.25,.6],atol=.01)
    with_unknown=pd.concat([df,df.assign(status=-1,cut=1)],ignore_index=True)
    np.testing.assert_allclose(calibrate(with_unknown)['survival'],fitted['survival'],atol=1e-8)


def test_grid_time_order_unit_zero_and_extreme():
    s=np.zeros((3,8))
    s[:,0]=1.5
    s[:,2]=.002
    s[:,6]=1+430/R
    s[:,5]=K/s[:,6]**1.5
    s[2]=[1.51092106,1.59366538,.0165495,1.66074362,4.65726101,.06242382,1.12379286,.11162]
    z=np.array([[0.,0.,15.],[2e-5,2e-5,15.],[1.54e-4,1.83e-4,15.]])
    days=np.tile([30.,90.,180.],(3,1))
    logs=np.tile(np.linspace(-20.,-44.,41),(185,1))
    cos=np.cos((np.arange(12)+.5)*np.pi/12)
    args=s,z,days,np.zeros(3),np.zeros(3,dtype=int),logs,cos
    cut=thresholds(*args,check=3)
    assert (np.diff(cut,axis=1)<=0).all()
    assert (cut[0]==len(GRID)).all()
    assert (cut[1]<len(GRID)).any()
    assert np.all(np.diff(1-exit_probability(cut,.2,.5),axis=1)<=0)
    z[0,1]=-1.
    with pytest.raises(ValueError):thresholds(*args)
