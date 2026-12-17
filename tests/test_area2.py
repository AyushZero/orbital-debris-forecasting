import numpy as np
import torch
from debris.model import Hybrid
from research.area2_fit import Selector,tensors
from research.area2_guard import guarded
from research.area2_rollout import grid
from research.compiled_orbit import propagate
from research.validate_adjoint import compare


def test_mask_order_and_training_statistics():
    rng=np.random.default_rng(1)
    rows=[dict(series=rng.normal(size=(n,7)).tolist(),context=rng.normal(size=9).tolist())
          for n in (5,7,11)]
    a,norm=tensors(rows,[0,1])
    rows[2]["series"]=(rng.normal(size=(17,7))+5000).tolist()
    rows[2]["context"]=[-999]*9
    b,norm2=tensors(rows,[0,1])
    assert norm==norm2
    net=Selector().double()
    torch.testing.assert_close(net(*a)[:2],net(*b)[:2])
    x,c,m=b
    torch.testing.assert_close(net(x.flip(1),c,m.flip(1)),net(*b))
    torch.testing.assert_close(net(*b).sum(1),torch.ones(3,dtype=torch.float64))


def test_exposure_and_bounds():
    assert grid(.002).min()==.002 and grid(.2).max()==.2
    assert np.isclose(guarded(.02,0.,.08),.08)
    assert np.isclose(guarded(.02,100.,.08),.04)
    assert .02<guarded(.02,1000.,.08)<.021
    assert np.isclose(guarded(.08,100.,.02),.04)


def test_compiled_adjoint_and_restart():
    torch.manual_seed(91)
    x=torch.tensor([6800000.,0.,0.,0.,-1000.,7600.],dtype=torch.float64)
    env=(torch.tensor([[1.5e11,0.,0.,2e8,3e8,0.]]*3,dtype=torch.float64),
         torch.linspace(-20,-40,41,dtype=torch.float64).repeat(2,1),
         torch.tensor([120.,125.],dtype=torch.float64),torch.arange(17,dtype=torch.float64),86000.)
    feat=torch.randn(6,4,dtype=torch.float64)
    net=Hybrid("joint")
    with torch.no_grad():
        net.density[-1].weight.normal_(0,.07)
        net.readout[-1].weight.normal_(0,.03)
    area=net.area(feat)[0].item()
    a,b=list(propagate(net,x,env,area,[600.,1201.5],60.))
    resumed=next(propagate(net,a,env,area,[1201.5],60.,start=600.))
    torch.testing.assert_close(b,resumed,rtol=1e-12,atol=1e-6)
    track=np.array([[0.,*x.numpy(),0.],[1201.5,*b.numpy(),0.]])
    track[1,1]+=100.
    errors=compare(net,track,0,feat,env)
    assert errors["gradient_relative"]<1e-5 and errors["loss_diff"]<1e-6
