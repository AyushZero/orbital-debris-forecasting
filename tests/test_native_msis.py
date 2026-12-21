import json
import sys
import pytest
import torch
from research.native_msis import ROOT,solve,forecast,objective,np
from research.native_transfer import propagate,initial


def test_msis_neutral_settings():
    s=initial([["1 23246U 91015G   07200.37494994  .01564912 -17338-4  16004-2 0  2419",
                "2 23246 007.1882 196.1690 1463342 304.5260 042.5172 12.94837920245142"]])
    d=s.new_tensor([1.5])
    x=s.new_zeros((1,34))
    x[:,27]=4.
    u=s.new_ones((1,8))*.2
    baseline=propagate(s,d,x,u,"adaptive")[1]
    p=solve(s,d,x,u,"adaptive",s.new_tensor([35.]),(0,0,1))[1]
    torch.testing.assert_close(baseline,p)
    assert not torch.allclose(p,solve(s,d,x,u,"adaptive",s.new_tensor([35.]),(1,.25,1))[1])


def test_objective_weights_horizons_equally():
    assert objective(np.array([2.,2.,5.,6.]),np.array([1,1,3,7]))==pytest.approx(
        objective(np.array([2.,5.,6.]),np.array([1,3,7])))


@pytest.mark.skipif(not (ROOT/"settings.json").exists(),reason="requires local study")
def test_msis_forecast(monkeypatch):
    monkeypatch.setitem(sys.modules,"sgp4.api",None)
    pairs=json.loads((ROOT.parent/"prop-v1/example.json").read_text())
    assert forecast(pairs,[1,3,7])[1]==forecast(pairs,[3])[0]
    with pytest.raises(ValueError):
        forecast(pairs,[9])
