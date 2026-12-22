import numpy as np
import torch
from types import SimpleNamespace
from research.cloud_calibration import baseline
from research.cloud_cal_score import gate,area_scatter,R
from research.cloud_cal_audit import interval,energy,PENALTY
from research.cloud_cal_contrast import adjusted


def test_lagged_density_no_future_or_yesterday():
    days = np.arange(12)
    logs = np.arange(12,dtype=float)
    logs[9:] = 999.
    med,scatter,count = baseline(days,logs,10,4)
    assert med==6.5 and count==4 and scatter>0
    assert baseline(days,logs,2,28)==(0.,0.,1)


def test_continuous_gate_crosses_old_threshold():
    s = torch.zeros((3,8),dtype=torch.double)
    s[:,6] = 1+400/R
    env = SimpleNamespace(log=(-torch.arange(41,dtype=s.dtype)/2).repeat(3,1))
    rate = 50/(360*R*s[:,6])*s.new_tensor([.99999,1.,1.00001])
    w = gate(s,(None,)*5+(rate,),env,torch.arange(3))
    assert (w.diff()>0).all() and abs(w[1]-.5)<1e-12
    assert w.diff().max()<1e-5


def test_prefix_uncertainty_ignores_recent_tokens():
    tok = torch.zeros(2,3,4,dtype=torch.double)
    tok[:,:,0] = tok.new_tensor([.1,.5,.75])
    tok[:,:,2] = tok.new_tensor([[99,1,1],[0,2,2]]).asinh()/4
    mask = torch.ones((2,3),dtype=torch.bool)
    s = area_scatter((tok,mask,None,tok.new_full((2,),.02)))
    np.testing.assert_allclose(s.numpy(),[0,np.log(2)],atol=1.e-10)


def test_energy_includes_exits():
    y = np.zeros((2,1,8))
    q = np.zeros((1,6))
    assert energy(y,q)[0]==PENALTY
    y[0,0,6] = 1
    assert energy(y,q)[0]==PENALTY/4
    y[1,0,6] = 1
    y[:,0,0] = [1,-1]
    assert energy(y,q)[0]==.5 and adjusted(y,q)[0]==0


def test_predictive_interval_has_correct_axis():
    a = np.arange(11)
    hit,width = interval(np.column_stack((a,2*a)),np.array([4,20]))
    assert hit.tolist()==[True,False]
    assert width.tolist()==[8,16]
