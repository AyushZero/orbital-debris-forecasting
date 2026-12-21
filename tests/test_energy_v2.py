import pytest
import numpy as np
import torch
from research import energy_prepare as prep
from research.energy_fit import Orbit,ROOT,read,forecast,fit,positions


def test_drivers_never_read_today_or_future(monkeypatch):
    past={i:[100+i]+[i]*8 for i in range(28)}
    monkeypatch.setattr(prep,"gfz",lambda:past)
    assert len(prep.drivers(28))==6
    with pytest.raises(KeyError):
        prep.drivers(29)


@pytest.mark.parametrize("arm",["drag","energy","weather","anchored"])
def test_joint_gradient(arm):
    net=Orbit(arm)
    x=torch.ones(1,67,dtype=torch.double)
    d=torch.tensor([7.],dtype=torch.double)
    b=torch.tensor([[.1,.2,.03,1.2,7100.,650000.]],dtype=torch.double)
    net(x,d,b).sum().backward()
    grad=net.head[-1].bias.grad
    assert torch.isfinite(grad).all()
    assert bool(grad[0]!=0)==(arm!="drag")
    assert bool(grad[-1]!=0)==(arm in ("weather","anchored"))
    assert torch.all(grad[1:5]!=0)


@pytest.mark.skipif(not (ROOT/"train.json").exists(),reason="local archives required")
def test_short_fit():
    rows=read(ROOT/"train.json")[:36]
    net=fit(rows,"weather",71,epochs=2)
    p=positions(rows,[net])
    assert np.isfinite(p).all()
    for r in rows:
        r["sgp4"]=None
        r["truth"]=None
    np.testing.assert_array_equal(p,positions(rows,[net]))
    with pytest.raises(AssertionError):
        fit([dict(rows[0],split="external")],"energy",71)


@pytest.mark.skipif(not (ROOT/"issued.json").exists(),reason="local forecasts required")
def test_frozen_replay():
    row=read(ROOT/"issued.json")[0]
    rec=next(r for r in read(ROOT/f"inputs-{row['year']}.json") if r["id"]==row["id"])
    d=(row["epoch"]-rec["origin"])/prep.DAY
    np.testing.assert_allclose(forecast(prep.history(rec),[d])[0],row["joint"],atol=1e-7,rtol=0)
