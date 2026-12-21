"""Coupled forecast invariants and local data replay."""
import pytest
import numpy as np
import json
from pathlib import Path
from research.coupled_ode import ROOT,forecast,tensor,dynamics,integrate,torch


def sample():
    return tensor([[1.,0.,.003,.2,1.,100.,.002,6650.,3.,0.,0.,0.,0.,.1]])


def test_zero_residual():
    s=sample()
    torch.testing.assert_close(dynamics(s,torch.zeros(1,7)),integrate(s,torch.zeros(1,5)))


def test_neural_components():
    u=torch.zeros(1,7,dtype=torch.double,requires_grad=True)
    dynamics(sample(),u).sum().backward()
    assert torch.isfinite(u.grad).all() and u.grad.abs().min()>0


@pytest.mark.skipif(not (ROOT/"combined.json").exists(),reason="needs local data")
def test_no_sgp4_or_horizon_leak(monkeypatch):
    import sys
    monkeypatch.setitem(sys.modules,"sgp4.api",None)
    pairs=json.loads(Path("results/prop-v1/example.json").read_text())
    q=forecast(pairs,[3])[0]
    np.testing.assert_allclose(q,forecast(pairs,[1,3,7])[1],rtol=0,atol=1e-6)


@pytest.mark.skipif(not (ROOT/"scores.csv").exists(),reason="needs local comparison")
def test_previous_scores_unchanged():
    import csv
    with Path("results/unified-v1/scores.csv").open() as f:
        previous={(r["id"],r["epoch"],r["h"]):float(r["unified"]) for r in csv.DictReader(f)}
    with (ROOT/"scores.csv").open() as f:
        new={(r["id"],r["epoch"],r["h"]):float(r["previous"]) for r in csv.DictReader(f) if r["split"]=="test"}
    assert new.keys()==previous.keys()
    np.testing.assert_allclose([new[k] for k in previous],list(previous.values()),atol=1e-6)
