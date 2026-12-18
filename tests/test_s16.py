import numpy as np
import torch
from research.s16_train import normalize,derivatives
from research.s16_report import effects,bootstrap,decision


def test_contrast_signs_and_decomposition():
    # Low population adds 2, low normalization subtracts 1.
    v = effects(dict(LL=6.,MM=5.,LM=7.,ML=4.))
    assert v["population"]==2 and v["normalization"]==-1 and v["interaction"]==0
    v = effects(dict(LL=8.,MM=5.,LM=7.,ML=4.))
    assert v["interaction"]==2
    assert v["population"]+v["normalization"]==v["LL_MM"]


def test_fixed_scaling_mask():
    rows = [dict(series=[[2.]*7],context=[1.]*13),dict(series=[[3.]*7,[5.]*7],context=[100.]*13)]
    stats = dict(mean=[1.]*7,std=[2.]*7,context_mean=[0.]*13,context_std=[1.]*13)
    seq,ctx,mask = normalize(rows,stats)
    assert mask.sum()==3 and seq[0,1].sum()==0
    assert seq[0,0,0]==.5 and ctx[1,1]==5.
    torch.testing.assert_close(normalize(rows[:1],stats)[1],ctx[:1])


def test_per_target_gradient():
    err = np.array([.3,-.6,.1])
    jac = np.arange(9.).reshape((3,3))
    for area in (.08,.23):
        u = torch.zeros(3,dtype=torch.double,requires_grad=True)
        raw = u*torch.tensor([1000.,20.,.04],dtype=torch.double)
        p = torch.cat((raw[:2],(raw[2:]+area).clamp(.002,.2)))
        res = torch.tensor(err)+torch.tensor(jac)@(p-p.detach())
        torch.log1p(res.square().sum()).backward()
        np.testing.assert_allclose(derivatives(err,jac,area),u.grad.numpy())


def test_balanced_parent_counts():
    labels = np.array(["a","b","a","b","a"])
    assert np.all((labels[bootstrap(labels)]=="a").sum(1)==3)


def test_gate():
    p={(h,m):dict(median=1.,mean=1.,p90=1.,failed=0)
       for h in (3,7,30) for m in ("s13","LM","MM")}
    assert not decision(p,0)["advance"]
    assert decision(p,-1)["advance"]
    p[7,"LM"]["mean"]=1.001
    assert not decision(p,-1)["advance"]
