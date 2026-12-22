import torch
from research.cloud_memory import Memory,inputs,moments,evolve,event,decode
from research.cloud_memory_train import objective


def test_closed_form_derivatives_and_constant_limit():
    z = torch.tensor([[.001,.0001,2.],[.002,.002,120.]],dtype=torch.double)
    d = torch.tensor([30.,180.],dtype=torch.double,requires_grad=True)
    loss,phase = moments(z,d)
    slope = torch.autograd.grad(phase.sum(),d,retain_graph=True)[0]
    rate = torch.autograd.grad(loss.sum(),d)[0]
    torch.testing.assert_close(slope,loss)
    torch.testing.assert_close(rate,z[:,1]+(z[:,0]-z[:,1])*torch.exp(-d/z[:,2]))
    torch.testing.assert_close(phase[1],z[1,0]*d[1]**2/2)


def test_memory_is_bounded_and_history_only():
    line = ["1 23246U 91015G   07200.37494994  .01564912 -17338-4  16004-2 0  2419",
            "2 23246 007.1882 196.1690 1463342 304.5260 042.5172 12.94837920245142"]
    row = dict(history=[line]*3,times=[0,3*86400,9*86400])
    s,x,a = inputs([row])
    torch.testing.assert_close((s,x,a),inputs([dict(row,targets={"30":"unused"})]))
    for mode in ("adaptive","shared","static"):
        z = Memory(mode)(x,a)
        assert (z[:,:2]>=0).all() and 2<=z[0,2]<=120
        p,v,valid = evolve(s,s.new_zeros(1),z)
        assert valid.all()
        torch.testing.assert_close(p,decode(s)[0])
        torch.testing.assert_close(v,decode(s)[1])


def test_phase_loss_is_periodic_but_rate_sensitive():
    z = torch.tensor([[1e-6,2e-6,12.]],dtype=torch.double)
    def loss(angle,change):
        return objective(z,torch.tensor([0]),*[z.new_tensor([v]) for v in
            (30.,90.,angle,change,1.)])
    torch.testing.assert_close(loss(.2,0),loss(.2+2*torch.pi,0))
    assert loss(.2,.01)>loss(.2,0)


def test_collision_exclusion():
    assert event("iridium")==event("cosmos2251")=="both2009"
    assert event("fengyun")!=event("cosmos1408")
