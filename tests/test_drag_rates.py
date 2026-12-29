import numpy as np
import pandas as pd
import pytest
import torch
from scipy.integrate import quad
from research.drag_rates import slope_features,fit,forecast,predict,fractions
from research.drag_forcing import integrate
from research.cloud_memory import moments


def test_curvature_reverse_time_and_wrapping():
    age=np.arange(10.,-1.,-1.)
    c=4e-6
    n=.067
    rate=n*1440*(1-3*c*age)
    angle=(1.23-n*1440*age+1.5*n*1440*c*age**2)%(2*np.pi)
    estimates=slope_features(age,rate/1440,angle,rate)
    np.testing.assert_allclose(estimates,[c,c],rtol=1e-9)
    keep=[0,-1]
    m,p=slope_features(age[keep],rate[keep]/1440,angle[keep],rate[keep])
    assert np.isnan(m) and np.isnan(p)
    m,p=slope_features(age[keep],rate[keep]/1440,angle[keep],rate[keep],continuous=False)
    assert m==pytest.approx(c) and np.isnan(p)


def test_time_integrals_recover_analytic():
    z=np.array([[4e-6,1e-6,15.],[2e-6,7e-6,15.]])
    days=np.array([.7,180.65])
    frac=np.array([.5,.8])
    d,phase=moments(torch.tensor(z),torch.tensor(days))
    got=integrate(z,frac,days,np.ones((2,183)))
    np.testing.assert_allclose(got,np.column_stack([d,phase]),rtol=1e-10)
    m,p=fractions(days)
    np.testing.assert_allclose(got[:,0]/days,z[:,0]*m+z[:,1]*(1-m))
    np.testing.assert_allclose(2*got[:,1]/days**2,z[:,0]*p+z[:,1]*(1-p))


def test_partial_day_forcing_and_no_future():
    z=np.array([[.003,.002,15.]])
    frac=np.array([.8])
    days=np.array([2.])
    values=np.array([[1.,.8,2.,np.nan]])
    out=integrate(z,frac,days,values)
    for i in range(2):
        f=lambda t:(.002+.001*np.exp(-t/15))*values[0,int(t+.8)]*(2-t)**i
        assert out[0,i]==pytest.approx(quad(f,0,2,points=[.2,1.2])[0])
    with pytest.raises(ValueError):integrate(z,frac,days,values[:,:2])


def test_synthetic_mixture_recovery():
    rng=np.random.default_rng(57)
    x=rng.uniform(1e-6,2e-5,(300,4))
    w=np.array([.1,.3,.4,.2,.5,.3,0,.2])
    days=rng.choice([1,7,30,90,180],len(x))
    a,b=moments(predict(x,w),torch.tensor(days,dtype=torch.double))
    frame=pd.DataFrame(dict(row=range(len(x)),days=days,h=days,family='synthetic',
        motion_c=a.numpy()/days,phase_c=2*b.numpy()/days**2))
    fitted=fit(frame,x,True)
    np.testing.assert_allclose(fitted,w,atol=1e-4)
    with pytest.raises(ValueError):predict(x,w*2)
    with pytest.raises(ValueError):forecast([{'cloud':'unregistered'}],30,None)
