import sys
import json
import pytest
import numpy as np
import torch
from research.native_ode import ROOT,propagate
from research.native_elements import initial,coefficients
from research.native_verify import check
from research.native_ode import flow,forecast
from research.native_history import history

PAIR=["1 23246U 91015G   07200.37494994  .01564912 -17338-4  16004-2 0  2419",
      "2 23246 007.1882 196.1690 1463342 304.5260 042.5172 12.94837920245142"]


def test_vallado():
    cases,n,valid,p,v=check()
    assert (cases,n,valid)==(9,158,158)
    assert p<1e-6 and v<1e-8


def test_native_no_ndot():
    altered=[PAIR[0][:33]+" .99999999"+PAIR[0][43:],PAIR[1]]
    s=initial([PAIR,altered])
    torch.testing.assert_close(s[0],s[1])


def test_native_zero_and_gradient():
    s=initial([PAIR])
    u=torch.zeros(1,8,dtype=torch.double,requires_grad=True)
    d=s.new_tensor([.75])
    q=propagate(s,d,u)
    torch.testing.assert_close(q[1],propagate(s,d)[1])
    q[1].sum().backward()
    assert torch.isfinite(u.grad).all() and u.grad.norm()>0


def test_scope():
    with pytest.raises(ValueError):
        initial([[PAIR[0],PAIR[1][:52]+" 1.00270000"+PAIR[1][63:]]])
    with pytest.raises(ValueError):
        history([PAIR]*3)


@pytest.mark.skipif(not (ROOT/"combined.json").exists(),reason="needs local models")
def test_native_replay(monkeypatch):
    monkeypatch.setitem(sys.modules,"sgp4.api",None)
    pairs=json.loads((ROOT.parent/"prop-v1/example.json").read_text())
    a=forecast(pairs,[1,3,7])
    b=forecast(pairs,[3])
    np.testing.assert_allclose(a[1]["position_km"],b[0]["position_km"],rtol=0,atol=1.e-6)
