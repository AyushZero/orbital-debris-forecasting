"""Offline checks of state propagation, event isolation and end-to-end replay."""
import json
from pathlib import Path
import numpy as np
import pytest
import torch
from research.unified_ode import tensor,integrate,forecast,inputs,encode
from research.unified_env import ROOT
from research.unified_train import partition


def test_partition():
    rows=[dict(id=str(i),group=k) for i,k in enumerate(["Collision","USA193","2012-044","2022-151"])]
    a,b,c=partition(rows,"Collision")
    assert [r["id"] for r in a]==["1"] and not b and c==rows[:1]


def test_gradient_and_convergence():
    s=tensor([[1.,0.,.003,.2,1.,100.,.002,6650.,3.,0.,0.,0.,0.,.1]])
    z=torch.zeros((1,5),dtype=torch.double,requires_grad=True)
    p=integrate(s,z)
    p.sum().backward()
    assert torch.isfinite(z.grad).all() and z.grad.abs().min()>0
    fine=integrate(s,z,64)
    assert (integrate(s,z,16)-fine).norm()<(p-fine).norm()<.1


def test_temporal_features():
    from research.unified_env import drivers
    from unittest.mock import patch
    data=np.zeros(8760)
    pair=["1 12345U 11001A   23100.12345678"]
    with patch("research.unified_env.dst",return_value=data),patch("research.unified_env.weather",return_value=(
            {k:[120]+[6]*8 for k in range(19450,19465)},np.ones(9))):
        a=drivers(pair)
        data[int(99.12345678*24):]=999
        assert a==drivers(pair)


@pytest.mark.skipif(not (ROOT/"combined.json").exists(),reason="local fit required")
def test_singleton_no_sgp4(monkeypatch):
    import sys
    monkeypatch.setitem(sys.modules,"sgp4.api",None)
    pairs=json.loads(Path("results/prop-v1/example.json").read_text())
    batch=forecast(pairs,[1,3,7],ROOT/"combined.json")
    one=forecast(pairs,[3],ROOT/"combined.json")
    np.testing.assert_allclose(batch[1],one[0],atol=1e-7,rtol=0)
    x,s=inputs([dict(pair=pairs[-1],x=x,state=s) for x,s in [encode(pairs,d) for d in [1,3,7]]])
    np.testing.assert_allclose(x,np.tile(x[0],(3,1)))
