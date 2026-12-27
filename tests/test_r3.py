import numpy as np
import torch
from research.r3_data import history_profiles, censor
from research.r3_train import split
from types import SimpleNamespace


def test_flat_history_and_causal_separation():
    h=torch.tensor([[-23.,-25.],[-24.,-26.]],dtype=torch.double)
    log=h[:,None].repeat(1,27,1)
    a=history_profiles(log)
    assert a.shape==(2,185,2)
    torch.testing.assert_close(a,h[:,None].expand_as(a))
    log[1,-7:]+=.8
    b=history_profiles(log)
    torch.testing.assert_close(a[0],b[0])
    torch.testing.assert_close(b[1,0],h[1]+.8)
    assert (b[1,-1]<b[1,0]).all()


def test_censored_dates():
    assert censor(np.array([-3,-1,0,1,3,np.nan])).tolist()==[1,-1,-1,-1,0,-1]


def test_no_held_or_validation_decay_labels():
    k=np.arange(4)
    a=SimpleNamespace(family=np.array(['fengyun','fengyun','both2009','both2009','cosmos1408']),
        train={'cosmos1408':[(k,k,k,k,90)]},status=np.array([[1],[1],[0],[0],[1]]),
        val=np.array([False,True,False,True,False]))
    train,valid,pools=split(a,'cosmos1408')
    assert train[0][0].tolist()==[0,2]
    assert valid[0][0].tolist()==[1,3]
    assert set(np.concatenate(pools)[:,0])=={0,2}
