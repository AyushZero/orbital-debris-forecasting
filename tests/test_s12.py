import numpy as np
import torch
import pytest
from research import s12_model as m
from research.s12_data import split


def test_split_by_id():
    rows = [dict(id=str(i),cloud=str(i%3)) for i in range(146)]
    assert split(rows)==split(rows[::-1])
    assert len({r["id"] for r in split(rows) if r["split"]=="valid"})==30


def test_normalization():
    rows = [dict(series=[[j]*7],context=[j]*13) for j in (1.,2.,30.)]
    a,norm = m.tensors(rows,[0,1])
    rows[-1] = dict(series=[[1e6]*7,[-2e6]*7],context=[1e6]*13)
    b,again = m.tensors(rows,[0,1])
    assert again==norm
    net = m.Encoder("joint")
    with torch.no_grad():
        net.head[2].weight.fill_(.2)
    torch.testing.assert_close(net(*a)[:2],net(*b)[:2])


@pytest.mark.parametrize("arm",list(m.MASKS))
def test_network_heads(arm):
    net = m.Encoder(arm)
    out = net(torch.ones(2,4,7,dtype=torch.double),torch.ones(2,13,dtype=torch.double),
              torch.ones(2,4,1,dtype=torch.double))
    assert torch.equal(out,torch.zeros_like(out))
    out.sum().backward()
    assert net.head[2].bias.grad.tolist()==[2*x for x in m.MASKS[arm]]


def test_physical_bounds():
    for sign,limit in [(-1,.002),(1,.2)]:
        p = m.physical(np.array([0,0,limit]),sign*np.ones(3))
        np.testing.assert_allclose(p,[1000*sign,20*sign,limit])


def test_loss_chain_rule(monkeypatch):
    def mock(r,p,hs,cols=()):
        return (np.array([p,p*2]),np.stack([np.eye(3),np.eye(3)*2]))
    monkeypatch.setattr(m,"rollout",mock)
    row = dict(base=[1.,2.,.08],targets={"1":[0.]*7,"3":[0.]*7})
    u = torch.tensor([.03,-.1,.25],dtype=torch.double,requires_grad=True)
    assert torch.autograd.gradcheck(lambda z:m.loss_one(row,z,"joint")[0],(u,))
