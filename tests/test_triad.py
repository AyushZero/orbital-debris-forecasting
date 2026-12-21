import pytest
import torch
import numpy as np
from research.triad_fit import ROOT,read,Phase,check,YEARS,collect,tensors
from research.triad_forecast import forecast
from research.triad_cartesian import differentiate


def test_centered_derivatives():
    t=np.array([-2.,0.,2.])
    p,v,a=differentiate(2+3*t+4*t*t)
    assert (p,v,a)==(2,3,8)


def test_hybrid_initialization():
    model=Phase("hybrid")
    d=torch.tensor([1.,30.],dtype=torch.double)
    x=torch.ones(2,88,dtype=torch.double)
    b=torch.ones(2,11,dtype=torch.double)
    z,v,a=model(x,b,d)
    assert all(torch.equal(t,torch.zeros_like(t)) for t in (z,v,a))
    z.sum().backward()
    assert model.net[-1].bias.grad.abs().sum()>0


@pytest.mark.skipif(not (ROOT/"test.json").exists(),reason="local archives required")
def test_event_separation_and_forecast_replay():
    check()
    pred=read(ROOT/"issued.json")
    assert len(pred)==len({(r["id"],r["h"]) for r in pred})
    first=pred[0]
    rec=next(r for r in read(ROOT/f"arcs-{first['uid'][:4]}.json") if r["uid"]==first["uid"])
    days=[rec["targets"][str(first["h"])]-rec["day"]]
    [z]=forecast(rec["tle"],days)
    for arm in ("sgp4","independent","periodic","numerical","hybrid","blend"):
        np.testing.assert_allclose(z[arm],first[arm],atol=1.e-6,rtol=0)
    assert 0<=z["decay_probability_estimate"]<=1


@pytest.mark.skipif(not (ROOT/"issued.json").exists(),reason="local archives required")
def test_independent_inputs():
    rows=collect("validation")[:5]
    for arm in ("independent","numerical"):
        a=tensors(rows,arm)
        b=tensors([dict(r,sgp4=None,sgp4u=None,truth=None,rate=None,accel=None) for r in rows],arm)
        assert all(torch.equal(x,y) for x,y in zip(a,b))

@pytest.mark.skipif(not (ROOT.parent/"triad-low-v1/test-issued.json").exists(),reason="local extension required")
def test_extension_replay():
    folder=ROOT.parent/"triad-low-v1"
    row=next(r for r in read(folder/"test-issued.json") if r["updated"] is not None)
    rec=next(r for r in read(folder/f"arcs-{row['uid'][:4]}.json") if r["uid"]==row["uid"])
    d=rec["targets"][str(row["h"])]-rec["day"]
    out=forecast(rec["tle"],[d],include_extended=True)
    np.testing.assert_allclose(out[0]["extended"],row["updated"],atol=1.e-6,rtol=0)
