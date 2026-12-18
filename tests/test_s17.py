import numpy as np
import pytest
import torch
from research.s17_train import contributions
from research.s17_report import bootstrap,decision


@pytest.mark.parametrize("clip", [True,False])
def test_parameter_gradients(clip):
    net = torch.nn.Linear(2,1,bias=False).double()
    x = torch.tensor([[30.,40.],[.3,-.4],[0.,0.]],dtype=torch.double)
    costs = list(net(x).flatten())
    loss,norms,w,cos,mean = contributions(costs,net,clip)
    loss.backward()
    expected = x.clone()
    if clip:
        expected[0] /= 50
    torch.testing.assert_close(mean,expected.mean(0))
    torch.testing.assert_close(net.weight.grad.flatten(),mean)
    assert w[2]==1 and not w.requires_grad
    assert norms.tolist()==[50.,.5,0.]
    assert cos<=1.000001


def test_opposing_gradients():
    net = torch.nn.Linear(1,1,bias=False).double()
    costs = list(net(torch.tensor([[20.],[-2.]],dtype=torch.double)).flatten())
    loss,_,_,_,mean = contributions(costs,net,True)
    assert mean.item()==0
    loss.backward()
    assert net.weight.grad.item()==0


def test_parent_counts():
    labels = np.array(["a","b","b"])
    idx = bootstrap(labels)
    assert idx.shape==(10000,3) and np.all((labels[idx]=="a").sum(1)==1)


def test_gate():
    p = {(h,m):dict(median=1.,mean=1.,p90=1.,failed=0)
         for h in (3,7,30) for m in ("LC","LL","s13")}
    assert decision(p,-1.)["advance"]
    assert not decision(p,0.)["advance"]
    p[30,"LC"]["mean"]=1.01
    assert not decision(p,-1.)["advance"]
