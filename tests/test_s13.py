import numpy as np
import pytest
import torch
from research import s13_train as fit
from research.s13_report import draws, compare


def row(cloud,t,labels=()):
    return dict(origin=[t],cloud=cloud,split="train" if cloud=="fengyun" else "collision",
                targets={str(h):[t+h]+[0.]*6 for h in labels},base=[0.,0.,.08])


def test_same_contributors_and_time_cutoff():
    rows = [row("fengyun",1,(1,3,7)),row("fengyun",3,(7,)),
            row("iridium",10),row("cosmos2251",11)]
    meta = fit.chronology(rows)
    assert meta["short"]["fit"]==meta["long"]["fit"]==1
    assert (meta["short"]["labels"],meta["long"]["labels"])==(2,3)
    with pytest.raises(AssertionError):
        fit.chronology(rows+[row("fengyun",10)])
    with pytest.raises(AssertionError):
        fit.chronology(rows+[row("fengyun",4,(1,7))])


def test_loss_horizons_and_failures(monkeypatch):
    def simulate(r,params,hs,cols):
        pos = np.zeros((len(hs),3))
        if 7 in hs:
            pos[-1] = np.nan
        return pos,np.zeros((len(hs),3,3))
    monkeypatch.setattr(fit,"rollout",simulate)
    r = row("fengyun",1,(1,3,7))
    u = torch.zeros(3,dtype=torch.double)
    assert fit.loss_one(r,u,"joint","short")== (0.,0)
    loss,n = fit.loss_one(r,u,"joint","long")
    assert n==1 and loss.item()==pytest.approx(np.log1p(20000**2)/3)
    with pytest.raises(AssertionError):
        fit.loss_one(row("iridium",1,(1,3)),u,"state","short")


def test_parent_resampling():
    labels = np.array(["a","b","a","a"])
    idx = draws(labels)
    assert np.all((labels[idx]=="b").sum(1)==1)
    x = np.array([1.,2.,3.,8.])
    result = compare(x+2,x,idx)
    assert result["lower"]==result["upper"]==2.
    assert result["losses"]==4
