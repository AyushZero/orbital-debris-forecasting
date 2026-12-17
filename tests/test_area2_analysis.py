import itertools
import numpy as np
import pytest
import torch
from research.area2_fit import Selector, tensors
from research.area2_guard import guarded
from research.area2_report import contrast, index
from research.area2_specificity import shuffled


def test_validation_outlier_cannot_change_training_or_padding():
    train=dict(series=[[0.]*7,[2.]*7],context=[1.]*9)
    probe=dict(series=[[1.e8]*7]*4,context=[-1.e8]*9)
    (x,c,mask),norm=tensors([train,probe],[0])
    short,ref=tensors([train],[0])
    assert norm==ref
    assert x[1].max()==5 and c[1].min()==-5
    model=Selector().double()
    torch.testing.assert_close(model(x,c,mask)[0],model(*short)[0])
    torch.testing.assert_close(model(x.flip(1),c,mask.flip(1)),model(x,c,mask))


def test_guard_shrinks_in_log_area():
    for proposal in (.005,.08):
        assert guarded(.02,0.,proposal)==pytest.approx(proposal)
        assert guarded(.02,100.,proposal)==pytest.approx(np.sqrt(.02*proposal))
        assert guarded(.02,1.e7,proposal)==pytest.approx(.02)


def test_missing_pairs_and_median_estimands():
    a=np.array([1.,2.,100.,np.nan,2.])
    b=np.array([5.,10.,3.,100.,np.nan])
    r=contrast("example","proposal","baseline",a,b)
    assert r["n"]==3 and r["wins"]==1
    assert r["difference"]==3 and r["median_paired_change"]==4


def test_reassignment_expectation():
    w=np.eye(3)
    c=np.array([[0.,1.,2.],[2.,0.,1.],[3.,1.,0.]])
    actual,expected,draws=shuffled(w,c,np.random.default_rng(42))
    exact=[np.mean(c[range(3),p]) for p in itertools.permutations(range(3))]
    assert actual==0 and expected==pytest.approx(np.mean(exact))
    assert draws.min()==0 and draws.max()==max(exact)


def test_duplicate_keys_rejected(tmp_path):
    path=tmp_path/"samples.csv"
    path.write_text("id,value\n1,a\n1,b\n")
    with pytest.raises(AssertionError):
        index(path)

