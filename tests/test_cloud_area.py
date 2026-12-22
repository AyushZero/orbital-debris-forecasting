import numpy as np
import torch
from research.cloud_area import Encoder,MEDIAN,mixture,length,penalty,prior
from research.cloud_area_train import ContextOnly
from research.cloud_density import AREA,Atmosphere,integrate,forcing,R
from research.cloud_area_synthetic import orbit
from types import SimpleNamespace


def test_spacecraft_mixture_and_length():
    np.testing.assert_allclose(length([0,1]),[.11,2])
    np.testing.assert_allclose(mixture(1.),[.78,-.9498,.3,-2,.3])
    np.testing.assert_allclose(mixture(10**-.8),[.46,-.6954,.2,-1.2,.5])
    assert .12<MEDIAN<.13
    assert prior(.3,2.)[0][1]<MEDIAN
    p = torch.tensor([.01,.1,.5],dtype=torch.double,requires_grad=True)
    penalty(p).sum().backward()
    assert p.grad.isfinite().all()


def test_permutation_and_padding_and_nonconstant():
    torch.manual_seed(5)
    m = Encoder()
    torch.nn.init.normal_(m.read[-1].weight)
    t = torch.randn(3,6,4,dtype=torch.double)
    mask = torch.tensor([[True,False,True,True,False,True]]*3)
    context = torch.randn(3,6,dtype=torch.double)
    raw = torch.tensor([.02,.05,.1],dtype=torch.double)
    y = m(t,mask,context,raw)
    perm = torch.randperm(6)
    torch.testing.assert_close(y,m(t[:,perm],mask[:,perm],context,raw))
    assert not torch.allclose(y,m(t+2,mask,context,raw))
    t[~mask] = 1000
    torch.testing.assert_close(y,m(t,mask,context,raw))
    ablate = ContextOnly()
    ablate.load_state_dict(m.state_dict())
    torch.testing.assert_close(ablate(t,mask,context,raw),ablate(t+1,mask,context,raw))


def test_area_scaling_does_not_mutate_weather():
    s = orbit(550,2)
    env = SimpleNamespace(log=s.new_full((1,41),-28.),drv=s.new_ones((1,3)),
        cos=torch.cos((torch.arange(12,dtype=torch.double)+.5)*np.pi/12))
    idx = torch.zeros(2,dtype=torch.long),s.new_zeros(2)
    days = s.new_tensor([5.,5.])
    q,ok = integrate(s,days,env,idx)
    other,_ = integrate(s,days,env,idx,area=s.new_full((2,),AREA))
    torch.testing.assert_close(q,other,atol=0,rtol=0)
    area = s.new_tensor([AREA/2,2*AREA],requires_grad=True)
    trial,_ = integrate(s,days,env,idx,area=area)
    assert trial[0,5]<q[0,5]<trial[1,5]
    trial[:,5].sum().backward()
    assert (area.grad>0).all()
    torch.testing.assert_close(env.log,s.new_full((1,41),-28.))
