import numpy as np
from research.h17 import peak_factor
from research.h17_transfer import predict


def test_peak_ignores_partial_days():
    history = {str(k):[100.] for k in range(69,101)}
    for k in range(97,101):
        history[str(k)] = [900.]
    assert peak_factor(history,100)==(1.,1.)
    for k in range(69,74):
        history[str(k)] = [300.]
    assert peak_factor(history,100)==(3.,1.5)


def test_transfer_uses_actual_year(monkeypatch):
    from research import h12, h16_model
    expected = h12.utc(2026)
    def stub(batches, manifest):
        assert h12.utc(2025)==expected
        return {"a":{"feedback":np.array([2.])}}, []
    monkeypatch.setattr(h16_model,"predictions",stub)
    out,_ = predict(2026,{}, {},1.125)
    assert out["a"]["constant"][0]==2.25
    assert h12.utc(2025)!=expected
