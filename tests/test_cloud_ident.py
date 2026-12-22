from types import SimpleNamespace
import numpy as np
import torch
from research.cloud_ident_train import model
from research.cloud_ident_scale import shifted
from research.cloud_ident_score import exposure,posterior,high_exposure
from research.cloud_density import AREA,forcing,R


def test_reference_and_fixed_density():
    h = torch.tensor([500.,400.],dtype=torch.double)
    d = h.new_tensor([[120.,120.,np.expm1(2.)],[130.,110.,5.]])
    net = model("anchored")
    with torch.no_grad():
        net.density.net[-1].weight.fill_(.3)
    assert abs(net.density(h,d)[0])<1e-14
    fixed = model("fixedrho")
    assert not any(p.requires_grad for p in fixed.density.parameters())
    assert torch.count_nonzero(fixed.density(h,d))==0


def setup_orbit():
    s = torch.zeros((2,8),dtype=torch.double)
    s[:,6] = 1+400/R
    env = SimpleNamespace(days=np.arange(21),cos=s.new_tensor([-.5,.5]),
        log=(-28-torch.arange(41,dtype=s.dtype)/2).repeat(21,1),
        drv=s.new_ones((21,3)))
    return s,env,torch.tensor([18,18])


def test_reciprocal_scaling_preserves_both_rates():
    s,env,j = setup_orbit()
    net = model("individual").density
    def calc(factor):
        return forcing(s[:,6]*R,s.new_full((2,),.02),s[:,0].cos(),env,j,
                       shifted(net,factor),area=AREA*factor)
    for a,b in zip(calc(1.),calc(1.25)):
        torch.testing.assert_close(a,b,rtol=1e-12,atol=0)


def test_fractional_prefix_exposure():
    s,env,j = setup_orbit()
    env.log[18] += np.log(2)
    env.log[19:] += 8
    f = s.new_tensor([.75,.25])
    age = s.new_tensor([4.25,6.5])
    c = forcing(s[:,6]*R,s[:,2],s[:,0].cos(),env,j-1)[0]
    drift = -torch.expm1(-3*c*(age+f))
    tokens = torch.stack([age/14,(drift*1e5).asinh()/5],1)[:,None]
    x = tokens,torch.ones((2,1),dtype=torch.bool),None,s.new_ones(2)
    a = exposure(s,(j,f),x,env,None)
    torch.testing.assert_close(a,s.new_full((2,),AREA),rtol=1e-10,atol=0)


def test_screen_uses_issue_rate():
    s,env,j = setup_orbit()
    x = (None,)*5+(s.new_tensor([1e-7,5e-5]),)
    assert high_exposure(s,x,env,j).tolist()==[False,True]


def test_prior_is_bounded_and_ordered():
    a = posterior(torch.tensor([.001,.01,.1,1.,2.],dtype=torch.double))
    assert (a.diff()>0).all() and .001<a.min() and a.max()<2
