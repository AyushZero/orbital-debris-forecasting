from types import SimpleNamespace
import numpy as np
import torch
from research.cloud_joint import Joint
from research.cloud_joint_env import trailing
from research.cloud_joint_train import cloud_loss
from research.cloud_density import integrate
from research.cloud_area_synthetic import orbit


def test_trailing_uses_only_current_and_previous_profiles():
    days = np.arange(32)
    log = np.log1p(days[:,None])
    drv = np.column_stack([days]*3)
    log[28:] = 100
    x,y = trailing(days,log,drv,np.array([27]))
    np.testing.assert_allclose(np.exp(x),15)
    np.testing.assert_allclose(y,14)


def test_distribution_loss_invariant_to_order():
    q = torch.randn(3,6,3,dtype=torch.double)
    assert cloud_loss(q,q.flip(1))<1e-10
    assert cloud_loss(q,q+1)>0


def test_joint_controls_and_gradients():
    torch.manual_seed(4)
    m = Joint()
    torch.nn.init.normal_(m.head[-1].weight,std=.1)
    x = torch.randn(3,6,4,dtype=torch.double)
    mask = torch.ones(3,6,dtype=torch.bool)
    mask[:,2] = False
    context = torch.randn(3,6,dtype=torch.double)
    raw = x.new_tensor([.02,.05,.1])
    args = context,raw,raw*.0001,raw*.0003
    area,tau,start = m(x,mask,*args)
    torch.testing.assert_close((area,tau,start),m(x.flip(1),mask.flip(1),*args))
    assert (area>0).all() and (tau>=2).all() and (tau<=120).all() and (start>=0).all()
    env = SimpleNamespace(log=x.new_full((1,41),-28.),drv=x.new_tensor([[110,120,7]]),
        cos=torch.cos((torch.arange(12,dtype=torch.double)+.5)*np.pi/12))
    ix = torch.zeros(3,dtype=torch.long),x.new_zeros(3)
    q,ok = integrate(orbit(450,3),x.new_full((3,),30.),env,ix,m.density,
                     area=area,tau=tau,initial_drag=start)
    assert ok.all()
    q[:,4].sum().backward()
    assert (m.head[-1].bias.grad.abs()>0).all()
    assert m.density.net[-1].bias.grad.abs().item()>0
    assert all(torch.isfinite(p.grad).all() for p in m.parameters())


def test_legacy_default_and_boundary():
    s = orbit(450,2)
    env = SimpleNamespace(log=s.new_full((1,41),-28.),drv=s.new_ones((1,3)),
        cos=torch.cos((torch.arange(12,dtype=torch.double)+.5)*np.pi/12))
    ix = torch.zeros(2,dtype=torch.long),s.new_zeros(2)
    args = s,s.new_full((2,),30.),env,ix
    torch.testing.assert_close(integrate(*args),integrate(*args,tau=15.,initial_drag=None),rtol=0,atol=0)
    _,ok = integrate(*args,initial_drag=s.new_tensor([.1,1.e-6]))
    assert ok.tolist()==[False,True]



def test_prefix_screen_needs_recent_support_and_large_jump():
    from research.cloud_area import features
    from research.cloud_joint import consistent_prefix
    s = orbit(450,3)
    env = SimpleNamespace(log=s.new_full((1,41),-28.),drv=s.new_ones((1,3)),
        cos=torch.cos((torch.arange(12,dtype=torch.double)+.5)*np.pi/12))
    ix = torch.zeros(3,dtype=torch.long),s.new_zeros(3)
    age = s.new_tensor([[10.,2.,1.],[10.,2.,.1],[10.,2.,1.]])
    drift = age*1e-5
    drift[:2,0] = .02
    x = features(s,age,(1-drift)*s[:,5,None],env,ix)
    screened = consistent_prefix(s,ix,x,env)
    assert screened[1][:,0].tolist()==[False,True,True]
    assert screened[3][0]<x[3][0]
    for a,b in zip(x,screened):
        torch.testing.assert_close(a[1:],b[1:],rtol=0,atol=0)
