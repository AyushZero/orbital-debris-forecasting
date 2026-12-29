from types import SimpleNamespace
import numpy as np
import pytest
import torch

from research.cloud_density import forcing,R
from research.decay_kernel import rates,forecast
from research.decay_msafe import vintage,parse
from research.decay_watch import assess
from research.resolved_breakup import resolved
from research.breakup_check import cdf,independent,CASES
from orbital_lab.fragmentation import yield_law


def inputs():
    state=np.zeros((1,8))
    state[0,[0,2,6]]=[1.3,.002,1+430/R]
    profiles=np.tile(np.linspace(-20.,-40.,41),(4,1))
    cos=np.cos((np.arange(12)+.5)*np.pi/12)
    return [state,np.array([2.]),8,np.array([0]),np.array([.25]),profiles,cos,
            np.array([.02]),np.array([10.]),np.array([1e-6]),np.zeros((1,1,11,3))]


def test_drag_agrees_with_torch_and_scales():
    s,_,_,_,_,log,cos,area,_,_,w=inputs()
    env=SimpleNamespace(log=torch.tensor(log),cos=torch.tensor(cos))
    a,e,i=s[:,6]*R,s[:,2],np.cos(s[:,0])
    ref=forcing(torch.tensor(a),torch.tensor(e),torch.tensor(i),env,torch.tensor([0]))
    for scale in [1.,2.]:
        got=rates(a[0],e[0],i[0],cos,log[0],area[0]*scale,w[0])
        np.testing.assert_allclose(got,np.array([r.item() for r in ref])*scale,rtol=1e-10)


@pytest.mark.parametrize('mode',[0,1,2])
def test_calendar_and_termination(mode):
    args=inputs()
    z=forecast(*args,mode)
    assert np.isinf(z[0,0]) and z[0,3]<430
    args[5][3]=0.
    np.testing.assert_array_equal(z,forecast(*args,mode))
    args[0][0,6]=1+90/R
    assert forecast(*args,mode)[0,0]==0
    args[1][0]=4.
    with pytest.raises(ValueError):forecast(*args,mode)
    args[1][0]=np.nan
    with pytest.raises(ValueError):forecast(*args,mode)


def test_prior_month_and_table_columns():
    assert vintage(np.datetime64('2022-01-01').astype(int))=='2021-12'
    header=b'Table 3 F10.7 50%\n'
    line=b'2022.0000 JAN 119 109 99 10 9 8\n'
    assert parse(header+line)=={'2022-01':(109,9)}
    with pytest.raises(ValueError):parse(header+line+line)


def test_no_future_prefix():
    with pytest.raises(ValueError,match='invalid issue'):
        assess([dict(times=[2],issue=1,history=[],id='1',cloud='cosmos1408')],'cosmos1408')


@pytest.mark.parametrize('case',list(CASES))
def test_resolved(case):
    t,p,v,e=CASES[case]
    m,l,a,dv,info=resolved(42,t,e,p,v)
    assert len(m)==round(independent(42,case,False)[-1])
    assert np.all((l>=.11)&(l<=2))
    np.testing.assert_allclose(m*a,.556945*l**2.0047077)
    assert np.linalg.norm(m@dv)<1e-7
    assert .5*np.sum(m[:,None]*dv**2)<=e*(1+1e-12)
    assert m.sum()+info['residual_kg']==pytest.approx(t+(p or 0))
    assert info['residual_kg']>=0
    assert np.all((cdf(l,a)>=0)&(cdf(l,a)<=1))
    np.testing.assert_array_equal(dv,resolved(42,t,e,p,v)[3])


def test_limits_and_regime_boundary():
    assert yield_law(1000,20,2000)['regime']=='catastrophic'
    assert yield_law(1000,20,1999)['regime']=='partial'
    with pytest.raises(ValueError):resolved(1,100,1e8,2,500)
    with pytest.raises(ValueError):resolved(1,100,1e4,max_count=100)
    with pytest.raises(ArithmeticError):resolved(1,1e-6,1.,max_attempts=2)
