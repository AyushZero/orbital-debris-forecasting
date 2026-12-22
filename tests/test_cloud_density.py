from types import SimpleNamespace
import numpy as np
import torch
from research.cloud_atmosphere import drivers,HEIGHTS
from research.cloud_density import AREA,CD,Density,forcing,integrate,initial,R


def fixture():
    s = initial([["1 23246U 91015G   07200.37494994  .01564912 -17338-4  16004-2 0  2419",
                  "2 23246 007.1882 196.1690 1463342 304.5260 042.5172 12.94837920245142"]])
    s[:,2] = .01
    s[:,6] = 6900/R
    s[:,5] = (398600.8/6900**3)**.5*60
    env = SimpleNamespace(log=s.new_tensor(np.log(1.e-12)-(HEIGHTS-400)/60).repeat(20,1),
                          drv=s.new_tensor([[110,120,7]]).repeat(20,1),
                          cos=torch.cos((torch.arange(12,dtype=torch.double)+.5)*np.pi/12))
    return s,env,(torch.tensor([0]),s.new_tensor([.1]))


def test_causal_weather_uses_only_complete_days():
    x = drivers(np.array([81]),{k:[k,3,5] for k in range(81)})
    np.testing.assert_allclose(x,[[80,40,4]])


def test_circular_limit_and_density_units():
    s,env,(j,_) = fixture()
    a = s.new_tensor([R+400])
    zero = a*0
    c,b = forcing(a,zero,zero,env,j)
    expected = .5*CD*AREA*86400*1.e-12*1000*(398600.8/a).sqrt()
    torch.testing.assert_close(c,expected,rtol=1e-10,atol=1e-14)
    assert b.abs().max()<1e-15
    assert forcing(a-50,zero,zero,env,j)[0]>c


def test_no_bstar_and_neutral_correction():
    s,env,index = fixture()
    d = s.new_tensor([8.])
    q,ok = integrate(s,d,env,index)
    assert ok.all()
    s[:,7] = -20
    y,valid = integrate(s,d,env,index,Density())
    torch.testing.assert_close(y,q,rtol=0,atol=0)
    assert valid.all() and y[0,6]<s[0,6]


def test_future_weather_diagnostic_is_isolated():
    s,env,index = fixture()
    d = s.new_tensor([7.])
    q,_ = integrate(s,d,env,index)
    env.log[1:] += 2
    torch.testing.assert_close(integrate(s,d,env,index)[0],q)
    assert integrate(s,d,env,index,observed=True)[0][0,6]<q[0,6]


def test_density_gradients_and_bound():
    s,env,index = fixture()
    net = Density()
    q,_ = integrate(s,s.new_tensor([5.]),env,index,net)
    q[:,4].sum().backward()
    assert net.net[-1].bias.grad.abs().item()>0
    with torch.no_grad():
        net.net[-1].bias.fill_(100)
    assert net(s[:,6],env.drv[:1]).abs().max()<=2
