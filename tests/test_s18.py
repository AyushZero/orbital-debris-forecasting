import numpy as np
import pytest
import torch
from research.s18_train import scale_only
from research.s18_score import guard
from research.s18_report import bootstrap, decision


@pytest.mark.parametrize("vectors", [
    [[30.,40.],[0.,1.]], [[10.,0.],[-2.,0.]], [[0.,0.],[0.,0.]],
    [[10.,0.],[-5.,0.],[-4.9,0.]]])
def test_scaled_direction_and_norm(vectors):
    x = torch.tensor(vectors,dtype=torch.double)
    model = torch.nn.Linear(2,1,bias=False).double()
    loss,_,weights,_,out = scale_only(list(model(x).flatten()),model)
    loss.backward()
    raw = x.mean(0)
    target = (x/x.norm(dim=1,keepdim=True).clamp_min(1.)).mean(0)
    torch.testing.assert_close(out.norm(),target.norm())
    torch.testing.assert_close(out,weights[0]*raw)
    torch.testing.assert_close(model.weight.grad.flatten(),out)
    assert torch.all(weights>=0) and not weights.requires_grad


def test_undefined_direction():
    model = torch.nn.Linear(1,1,bias=False).double()
    costs = model(torch.tensor([[4.],[-2.],[-2.]],dtype=torch.double)).flatten()
    with pytest.raises(ArithmeticError):
        scale_only(list(costs),model)


def test_guard():
    r = dict(status="angle",base=[0.,0.,.08])
    assert guard(r,[1.,2.,3.])==r["base"]
    assert guard(dict(r,status="ok"),[1.,2.,3.])==[1.,2.,3.]


def test_bootstrap():
    parents = np.array(["b","a","b","b"])
    draws = bootstrap(parents)
    assert draws.shape==(10000,4)
    assert np.all((parents[draws]=="a").sum(1)==1)
    np.testing.assert_array_equal(draws,bootstrap(parents))


def test_gate():
    p = {(h,m):dict(median=1.,mean=1.,p90=1.,failed=0)
         for h in (3,7,30) for m in ("MC","MB","s13")}
    assert decision(p,-1,5)["advance"]
    assert not decision(p,0,6)["advance"]
    assert not decision(p,-1,4)["advance"]
    p[3,"MC"]["p90"] += 1
    assert not decision(p,-1,6)["advance"]
