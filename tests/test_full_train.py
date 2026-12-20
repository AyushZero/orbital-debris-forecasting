import numpy as np
import pytest
import torch

from research import full_train as full


def test_timing_and_pilot_boundary():
    t = np.array([0,14,15,17,21,45])*full.DAY
    assert list(full.matches(t,1))==["1","3","7","30"]
    t[-1] += 1
    assert "30" not in full.matches(t,1)
    rows = [dict(id=str(i),split=s,epochs={"30":0}) for i,s in
            enumerate(["train"]*15+["test","validation","replay"])]
    selected = full.split_rows(rows,True)
    assert len(selected)==12
    assert all(int(r["id"])<15 for r in selected)
    assert full.split_rows(rows,False)==rows


def test_frozen_input_refuses_overwrite(tmp_path):
    p = tmp_path/"frozen.json"
    full.lock(p,{"a":1})
    full.lock(p,{"a":1})
    with pytest.raises(RuntimeError):
        full.lock(p,{"a":2})
    assert full.o.read(p)=={"a":1}


def test_objective_gradient_and_failure(monkeypatch):
    def fake(root,r,p,grad):
        return np.array([p,[np.nan]*3]),np.array([np.eye(3),np.full((3,3),np.nan)])
    monkeypatch.setattr(full,"rollout",fake)
    p = np.array([1.,2.,3.])
    loss,g,n = full.objective((None,{"id":"mock"},p,np.zeros((2,3)),True))
    assert n==1
    assert loss==pytest.approx((np.log1p(14)+np.log1p(full.FAIL**2))/2)
    np.testing.assert_allclose(g,p/15)
    u = torch.ones((1,3),dtype=torch.double,requires_grad=True)
    full.physical(np.array([[0.,0.,.2]]),u).sum().backward()
    torch.testing.assert_close(u.grad,torch.tensor([[1000.,20.,0.]],dtype=torch.double))


def test_device_selection_respects_parity_and_timing(tmp_path,monkeypatch):
    from research import cuda_batch as gpu
    monkeypatch.chdir(tmp_path)
    root = tmp_path/"results/device-v2"
    root.mkdir(parents=True)
    report = dict(kernel=full.digest(gpu.KERNEL),device="mock",workers=4,
                  train=dict(passed=True,cpu=[1],gpu=[3]),
                  perturbed=dict(passed=True),validation=dict(passed=True,cpu=[10],gpu=[2]))
    class MockGPU:
        def getDeviceProperties(self,index):
            return {"name":b"mock"}
    from types import SimpleNamespace
    monkeypatch.setattr(gpu,"backend",lambda:(SimpleNamespace(cuda=SimpleNamespace(runtime=MockGPU())),None))
    full.atomic(root/"timing.json",report)
    assert full.select_devices("auto",4)==dict(training="cpu",validation="cuda")
    assert full.select_devices("cpu",4)["validation"]=="cpu"
    assert full.select_devices("auto",2)["validation"]=="cpu"
    report["perturbed"]["passed"]=False
    full.atomic(root/"timing.json",report)
    assert full.select_devices("auto",4)["validation"]=="cpu"
