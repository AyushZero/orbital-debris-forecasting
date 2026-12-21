import sys
import pytest
from research.native_transfer import ROOT, json, torch, initial, propagate, forecast

PAIR=["1 23246U 91015G   07200.37494994  .01564912 -17338-4  16004-2 0  2419",
      "2 23246 007.1882 196.1690 1463342 304.5260 042.5172 12.94837920245142"]


def test_motion_and_gradients():
    s=initial([PAIR])
    x=s.new_zeros((1,34))
    x[:,27]=6
    u=s.new_zeros((1,8),requires_grad=True)
    z,p,_,_=propagate(s,s.new_tensor([1.]),x,u)
    assert z[0,6]<s[0,6]
    p.sum().backward()
    assert torch.isfinite(u.grad).all() and u.grad.norm()>0
    z=propagate(s,s.new_zeros(1),x,u)[0]
    torch.testing.assert_close(s,z)


@pytest.mark.skipif(not (ROOT/"issued.json").exists(),reason="requires trained weights")
def test_replay(monkeypatch):
    monkeypatch.setitem(sys.modules,"sgp4.api",None)
    pairs=json.loads((ROOT.parent/"prop-v1/example.json").read_text())
    for fold in ("combined","USA193","Collision"):
        path=ROOT/(fold+".json")
        assert forecast(pairs,[1,3],path)[1]==forecast(pairs,[3],path)[0]
    with pytest.raises(ValueError):
        forecast(pairs,[8])
