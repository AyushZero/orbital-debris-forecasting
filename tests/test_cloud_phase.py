import numpy as np
import pytest
import torch
from research.cloud_phase import Companion,companions
from research.cloud_phase_audit import circular_w1,latitude_arg
from research.cloud_phase_cycles import unwrap,DAY


def test_phase_crosses_seam_and_ignores_order():
    a = np.deg2rad(np.array([359.,180.]))
    b = np.deg2rad(np.array([180.,1.]))
    assert circular_w1(a,b)==pytest.approx(1)
    assert circular_w1(a,a[::-1])==pytest.approx(0)
    assert circular_w1(a+2,a[::-1]+2)==pytest.approx(0)
    p = np.array([[1.,0.,0.],[0.,0.,1.]])
    v = np.array([[0.,0.,1.],[-1.,0.,0.]])
    np.testing.assert_allclose(latitude_arg(p,v),[0,np.pi/2])


def test_cycle_count_rejects_ambiguous_arcs():
    days = np.array([0.,.8,2.,10.,11.])
    theta = .4+days*15.1*2*np.pi
    out,valid = unwrap(days*DAY,theta%(2*np.pi),np.full(5,15.1))
    np.testing.assert_allclose(out[:3],theta[:3])
    assert valid.tolist()==[True,True,True,False,False]
    _,valid = unwrap(days[:2]*DAY,theta[:2]%(2*np.pi),np.array([14.2,16.]))
    assert not valid[-1]


def test_only_causal_companions_from_same_event():
    rows = [dict(id=str(i),cloud=c,issue=t*DAY,times=[t*DAY])
            for i,(c,t) in enumerate([("iridium",10),("cosmos2251",9),("iridium",11),
                                       ("fengyun",10),("iridium",6),("iridium",9)])]
    s = torch.zeros((6,8),dtype=torch.double)
    s[:,6] = 1.1
    s[-1,6] = 1.2
    a = s.new_ones(6)
    b = s.new_tensor([.1,2.,.9,.2,4.,4.])
    context,count = companions(rows,s,(a,b))
    assert count[0]==1 and count[3]==0
    assert context[0,0].item()==pytest.approx(np.log(2))
    b[0] = 10
    b[2:] = 100
    torch.testing.assert_close(context[0],companions(rows,s,(a,b))[0][0])
    with pytest.raises(ValueError):
        companions(rows[:1]*2,s[:2],(a[:2],b[:2]))


def test_empty_peer_branch_is_neutral():
    m = Companion()
    with torch.no_grad():
        m.effect.weight.fill_(1.)
    x = torch.ones((2,3),dtype=torch.double)
    h = x[:,0]*500
    torch.testing.assert_close(m.condition(x*0)(h,x),m.density(h,x))
    assert ((m.condition(x)(h,x)-m.density(h,x)).abs()<=.2).all()
