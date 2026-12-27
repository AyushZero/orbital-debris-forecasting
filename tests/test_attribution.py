import numpy as np
import pandas as pd
import torch
from research.attribution import regression,Memory
from research.attribution_audit import interval,describe

def test_matched_start_and_parameter_count():
    x=torch.arange(55,dtype=torch.double).reshape(5,11)/50
    a=torch.arange(15,dtype=torch.double).reshape(5,3)*1e-6
    reg=regression()
    assert sum(p.numel() for p in reg.parameters())==25
    torch.testing.assert_close(reg(x,a),Memory('shared')(x,a),rtol=0,atol=0)
    with torch.no_grad():
        reg.net.linear.bias.copy_(x.new_tensor([1.,-2.]))
        reg.net.linear.weight[:,0]=1.
    start,end,tau=reg(x,a).T
    torch.testing.assert_close(start,a[:,0]*(1+.25*(x[:,0]+1).tanh()))
    torch.testing.assert_close(end,torch.lerp(a[:,1],a[:,2],(x[:,0]-2).sigmoid()))
    assert tau.unique().numel()==1 and 2<tau[0]<120

def test_paired_interval_preserves_differences():
    x=np.arange(20.)
    g=pd.DataFrame(dict(cloud=['a']*5+['b']*15,shared=x,regression=x+2))
    np.testing.assert_array_equal(interval(g),[-2,-2])
    for col in ['shared_failed','regression_failed','fixed','static','sgp4']:g[col]=0
    for i in range(5):g['seed'+str(i)]=x
    stats=describe(g)
    assert stats['delta']==-2 and stats['wins']==20 and stats['seed_wins']==5
