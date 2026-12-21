import csv,json
import numpy as np
import pytest
from research.adaptive_ode import ROOT,tensor,area_proxy,torch,forecast,Adaptive


def test_drag_proxy_scaling():
    s=tensor([[1.,0.,.002,.2,1.,100.,.002,6650.,3.]])
    a=area_proxy(s,tensor([1.]))
    s[:,6]*=2
    assert a.item()>0
    torch.testing.assert_close(area_proxy(s,tensor([1.])),2*a)


def test_gate_has_gradient():
    net=Adaptive()
    x=torch.randn(5,33,dtype=torch.double)
    with torch.no_grad():
        net.head[-1].bias.fill_(.1)
    net(x).sum().backward()
    assert torch.isfinite(net.gate[-2].weight.grad).all()
    assert net.gate[-2].weight.grad.abs().sum()>0


@pytest.mark.skipif(not (ROOT/"issued.json").exists(),reason="local adaptive files required")
def test_fresh_replay(monkeypatch):
    import sys
    monkeypatch.setitem(sys.modules,"sgp4.api",None)
    out=json.loads((ROOT/"issued.json").read_text())
    uid,h=out["keys"][0]
    rec=next(r for r in json.loads((ROOT/f"arcs-{uid[:4]}.json").read_text()) if r["uid"]==uid)
    d=rec["targets"][str(h)]-rec["day"]
    p=forecast(rec["tle"],[d])[0]
    np.testing.assert_allclose(p,out["points"]["adaptive"][0],rtol=0,atol=1.e-6)


@pytest.mark.skipif(not (ROOT/"test.csv").exists(),reason="local adaptive files required")
def test_launch_exclusion():
    def launches(folder):
        return {r["event"] for f in folder.glob("arcs-*.json") for r in json.loads(f.read_text())}
    assert launches(ROOT).isdisjoint(launches(ROOT/"train"))
    with (ROOT/"test.csv").open() as f:
        rows=list(csv.DictReader(f))
    assert any(r["epoch"].startswith("20") for r in rows)
    assert len(rows)==len(set((r["id"],r["epoch"],r["h"]) for r in rows))
