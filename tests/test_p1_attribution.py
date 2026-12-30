import pandas as pd
import pytest
import torch
from research.p1_replay import controls
from research.cloud_memory import Memory,moments
from research.p1_score import gate

def test_untrained_identity():
    anchors=torch.tensor([[1.,2.,3.],[0.,1.,.5]],dtype=torch.double)
    q=controls(anchors)
    torch.testing.assert_close(q['untrained'],Memory('shared')(torch.randn(2,11,dtype=torch.double),anchors))
    d=torch.tensor([30.,180.],dtype=torch.double)
    a,b=moments(q['constant'],d)
    torch.testing.assert_close(a,d*anchors[:,0])
    torch.testing.assert_close(b,d*d*anchors[:,0]/2)

def test_gate():
    d=pd.DataFrame([dict(h=h,family=g,radius=150,panel='matched',width=w,name=m,
        mae=.9 if m=='x' else 1.,rmse=1.,within=.6)
        for w in (.25,1.,3.) for h in (90,180) for g in 'abc' for m in 'xy'])
    assert gate(d,'x','y')['passed']
    d.loc[(d.name=='x')&(d.width==3),'mae']=1.01
    assert not gate(d,'x','y')['passed']
    with pytest.raises(ValueError):gate(d.iloc[:-1],'x','y')
    with pytest.raises(ValueError):gate(pd.concat([d,d]),'x','y')

