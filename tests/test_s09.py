import numpy as np
import erfa
import torch
from astropy import units as u
from astropy.coordinates import CartesianRepresentation,GCRS,ITRS
from astropy.time import Time
from debris.prepare import utc,DAY
from debris.model import R,MU
from research.s09_density import location,rotations,ellipse,work
from research.s09_physics import synthetic


def test_geodetic_interpolation():
    origin = utc("2009-03-15")
    t = np.array([0.,93.,1811.,3751.,DAY*3+1700.,29*DAY+2500.])
    r = np.random.default_rng(9).normal(size=(len(t),3))
    r *= (R+300000)/np.linalg.norm(r,axis=1)[:,None]
    lon,lat,alt = location(rotations(origin,30*DAY),t,r)
    reconstructed = erfa.gd2gc(1,np.deg2rad(lon),np.deg2rad(lat),alt*1000)
    times = Time(origin+t,format="unix")
    xyz = GCRS(CartesianRepresentation(r.T*u.m),obstime=times).transform_to(ITRS(obstime=times))
    np.testing.assert_allclose(reconstructed,xyz.cartesian.xyz.to_value(u.m).T,atol=.1,rtol=0)


def test_quadrature_geometry_and_rotating_air():
    t,r,v = ellipse(synthetic(230,1000,90))
    height = (np.linalg.norm(r,axis=1)-R)/1000
    np.testing.assert_allclose([height.min(),height.max()],[230.,1000.])
    energy = np.sum(v*v,axis=1)/2-MU/np.linalg.norm(r,axis=1)
    assert np.ptp(energy)<1e-6
    rho = np.ones_like(t)*1e-12
    static = work(r,v,rho,False)
    np.testing.assert_allclose(static,1.1*rho*np.linalg.norm(v,axis=1)**3)
    assert np.all(work(r,v,rho)>static)


def test_arc_limits_and_single_window_identity():
    from research.s09_arcs import windows,solve_arcs,orbit
    t = np.array([0.,1.,2.,6.,7.,8.,9.,10.,11.])*DAY
    assert list(windows(t))==[(5,8),(3,5),(3,3),(0,2)]
    assert all(t[j]-t[i]<=3*DAY for i,j in windows(t))
    rng = np.random.default_rng(91)
    J = rng.normal(size=(9,3))*[1.,500.,5000.]
    b = rng.normal(size=9)*10000.
    np.testing.assert_allclose(solve_arcs([(J,b)],.08),orbit.solve(J,b,.08,[0,1,2]))
    assert np.array_equal(solve_arcs([],.02),np.zeros(3))


def test_shared_force_separate_states():
    from research.s09_arcs import solve_arcs
    # Orthogonal synthetic sensitivities with equal and opposite area evidence.
    J = np.diag([1.,100.,4000.])
    b = np.array([-100.,500.,2000.])
    fitted = solve_arcs([(J,b),(J,-b)],.08)
    np.testing.assert_allclose(fitted[2],0.,atol=1e-10)
    assert fitted[0]>0 and fitted[1]<0


def test_selection_determinism_and_future_mask():
    from research.s09_select import sample
    from research.s09_arcs import history
    rows = [dict(id=str(k),peri=k) for k in range(12)]
    assert sample(rows,6)==sample(rows[::-1],6)
    assert [r["id"] for r in sample(rows,6)[:3]]==["0","1","2"]
    x = np.tile([0.,7000000.,0.,0.,0.,7500.,0.,0.],(20,1))
    x[:,0] = np.arange(20)*DAY
    a,target = history(x)
    assert target[0]-a[-1,0]==2*DAY
    a = a.copy()
    x[13:,1:4] *= 1.02
    b,_ = history(x)
    np.testing.assert_equal(a,b)


def test_local_constant_correction_and_domain():
    from research.s09_density import forecast
    from research.s07_orbit import inputs,context
    from debris.model import Hybrid,cartesian
    class Constant:
        def logs(self,t,r,local):
            return np.zeros(len(t)),np.zeros(len(t)),np.zeros(len(t))
    # This geometry check only needs deterministic persistence drivers.
    net = Hybrid("fixed").eval()
    day = int(utc("2009-03-15")//DAY)
    weather = {d:[120.,7.]+[2.]*8 for d in range(day-81,day)}
    y = synthetic(280,2300,0)
    origin = np.r_[utc("2009-03-15"),cartesian(torch.tensor(y)).numpy()]
    args = inputs(net,context(weather,origin,6000,"persistence"))
    a,ra = forecast(y,6000.,.02,args,None,"profile")
    b,rb = forecast(y,6000.,.02,args,Constant(),"local")
    np.testing.assert_equal(a,b)
    assert ra["status"]==rb["status"]=="upper" and rb["held_blocks"]==1
