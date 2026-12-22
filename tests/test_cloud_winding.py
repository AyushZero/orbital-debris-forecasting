import numpy as np
import torch
from research.cloud_winding_labels import nodes,TAU
from research.cloud_winding_train import winding_loss,circular_loss,angular_moments


def test_whole_turn_only_changes_cumulative_loss():
    z = torch.zeros(2,8,dtype=torch.double)
    z[:,5] = .06
    labels = z.new_tensor([[30.,.06,0.,0.],[90.,.06,float("nan"),0.]])
    assert winding_loss(z,labels)[1]==0
    z[0,4] = TAU
    assert winding_loss(z,labels)[1]>0
    assert circular_loss(z,labels)<1e-15
    z[1,5] += .001
    assert winding_loss(z,labels)[0]>0


def test_ambiguous_turns_keep_finite_gradients():
    z = torch.ones(3,8,dtype=torch.double,requires_grad=True)
    labels = z.new_tensor([[1.,.05,float("nan"),1.]]*3)
    rate,turn = winding_loss(z,labels)
    assert turn==0
    (rate+turn+circular_loss(z,labels)).backward()
    assert torch.isfinite(z.grad).all()
    assert z.grad[:,5].abs().min()>0


def test_interior_observations_use_real_times():
    times = np.array([-1,0,.3,.5,.71,1.])
    assert nodes(times,0,1)==[2,4]
    assert nodes(np.array([-1.,0.,1.]),0,1)==[]


def test_angular_moments_seam_and_order():
    angle = torch.tensor([[-.1,.2,1.]],dtype=torch.double)
    def moments(a):
        zero = torch.zeros_like(a)
        p = torch.stack((a.cos(),zero,a.sin()),-1)
        v = torch.stack((-a.sin(),zero,a.cos()),-1)
        return angular_moments(p,v)
    torch.testing.assert_close(moments(angle),moments(angle.flip(1)+TAU))
    assert not torch.allclose(moments(angle),moments(angle+.5))


def test_mixed_launches_excluded_from_extra_supervision():
    from research.cloud_winding_labels import consistent_arc
    row = {"history":[["1 49553U 82092A"]],"targets":{"7":[0,["1 49553U 82092B"]]}}
    assert consistent_arc(row)
    row["targets"]["30"] = [1,["1 49553U 99025A"]]
    assert not consistent_arc(row)
