import numpy as np
import pytest
import torch
from research.decay_fit import ROOT,read,forecast,feedback,Decay,development,ACCIDENT
from research.energy_prepare import history,DAY


def test_decay_limit_and_gradient():
    t=torch.tensor([[0.,1.,5.,30.]],dtype=torch.double)
    rate=torch.tensor([.1],dtype=torch.double,requires_grad=True)
    f=feedback(t,torch.ones_like(t),rate)
    assert f[0,0].item()==pytest.approx(1.,abs=.00001)
    assert (f.diff()>0).all() and f.max()<7
    f.sum().backward()
    assert 0<rate.grad.item()<100


def test_variable_effective_area():
    m=Decay("variable")
    x=torch.zeros(1,67,dtype=torch.double)
    b=torch.tensor([[0.,.1,2.,1.,6700.,650000.]],dtype=torch.double)
    d=torch.tensor([7.],dtype=torch.double)
    with torch.no_grad():
        m.head[-1].bias[4]=1
    _,_,a,beta=m.dynamics(x,d,b)
    assert beta.std()>.01 and (a>0).all()


@pytest.mark.skipif(not (ROOT/"issued.json").exists(),reason="requires local tracking archives")
def test_exclusion_and_replay():
    train,val=development()
    test=read(ROOT/"issued.json")
    assert {r["id"] for r in train+val}.isdisjoint(r["id"] for r in test)
    assert not {r["cloud"] for r in train+val}&ACCIDENT
    for y in (2008,2019):
        r=next(z for z in test if z["year"]==y)
        rec=next(z for z in read(ROOT/f"inputs-{y}.json") if z["id"]==r["id"])
        p=forecast(history(rec),[(r["epoch"]-rec["origin"])/DAY])[0]
        np.testing.assert_allclose(p,r["selected"],atol=1.e-7,rtol=0)
