import numpy as np
import pytest
import torch
from research.periodic_replay import DAY,schedule,select,gp
from research.periodic_phase import decompose
from research.cloud_memory import moments


def track(days):
    ts=[t*DAY for t in days]
    return ts,{t:str(t) for t in ts}


ROW=dict(id='dummy',cloud='fengyun',times=[-7*DAY,0],history=['old','base'],issue=0)


def test_clock():
    assert schedule(0,180,7,0)[-1]==175*DAY
    assert schedule(0,180,30,0)[-1]==150*DAY
    assert schedule(0,30,30,0)==[]
    assert schedule(0,30,7,1)[-1]==27*DAY


def test_lag_and_future_exclusion():
    prefix,newest,n=select(ROW,track(range(-14,31)),30,7,1)
    assert prefix['times'][-1]==27*DAY and n==4 and newest[0]==27*DAY
    assert len(prefix['history'])==15
    assert select(ROW,track(range(-14,28)),30,7,1)==(prefix,newest,n)
    assert select(ROW,track(range(-14,31)),30,7,0)[0]['times'][-1]==28*DAY


def test_gap_keeps_last_eligible_and_exposes_latest():
    prefix,newest,n=select(ROW,track([0,7,28]),30,7,0)
    assert n==1 and newest[0]==28*DAY and prefix['times']==[0,7*DAY]
    assert select(ROW,track([]),30,7,0)==(ROW,(0,'base'),0)
    with pytest.raises(ValueError):gp((10,None),10)


@pytest.mark.parametrize('column',[0,1,2])
def test_phase_swap(column):
    s=torch.ones(2,8,dtype=torch.double)
    d=s.new_tensor([5.,180.])
    reg=s.new_tensor([[1e-6,2e-6,20.],[2e-6,1e-6,20.]])
    shared=reg.clone()
    shared[:,column]*=1.5
    parts=decompose(s,d,shared,reg)
    expected=torch.rad2deg(3*1440*(moments(shared,d)[1]-moments(reg,d)[1])).numpy()
    np.testing.assert_allclose(parts[:,column],expected)
    np.testing.assert_array_equal(np.delete(parts,column,axis=1),0.)
