"""Local geometric encounter benchmark with known two-body crossings."""
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
import torch
from debris.model import Hybrid, R, MU
from debris.fast_forecast import propagate
from research.simulator import atmosphere
from research.s04g_state import receipt, save_csv

ROOT = Path("results/s06-v1")


def circular(radius,angle,crossing):
    omega = np.sqrt(MU/radius**3)
    phi = -omega*crossing
    u = np.array([1.,0.,0.])
    v = np.array([0.,np.cos(angle),np.sin(angle)])
    return torch.tensor(np.r_[radius*(np.cos(phi)*u+np.sin(phi)*v),
                              radius*omega*(-np.sin(phi)*u+np.cos(phi)*v)])


def closest(relative,times):
    """Return sampled minimum and refined minimum, including boundary cases."""
    if len(times)<2 or not np.all(np.diff(times)>0):
        raise ValueError("require ordered time samples")
    def slope(t):
        state = relative(t)
        return state[:3]@state[3:]
    def distance(t):
        return float(np.linalg.norm(relative(t)[:3]))
    grid = min((distance(t),t) for t in times)
    candidates = [grid]
    for a,b in zip(times,times[1:]):
        if slope(a)<0<slope(b):
            t = brentq(slope,a,b,xtol=1e-11)
            candidates.append((distance(t),t))
    return grid,min(candidates)


def scenario(degrees,miss,crossing):
    radius = R+500000.
    primary = circular(radius,0.,crossing)
    secondary = circular(radius+miss,np.deg2rad(degrees),crossing)
    net,env = Hybrid("fixed",forces=set()),atmosphere(1.)
    def relative(t):
        def state(y):
            return next(propagate(net,y,env,.02,[float(t)],60.)).numpy()
        return state(secondary)-state(primary)
    grid,(distance,t) = closest(relative,np.arange(0.,241.,60.))
    return dict(angle=degrees,offset_m=miss,crossing=crossing,grid_m=grid[0],grid_s=grid[1],
                tca_s=t,range_m=distance,speed_ms=np.linalg.norm(relative(t)[3:]),
                grid_contact=int(grid[0]<=.5),contact=int(distance<=.5))


def main():
    ROOT.mkdir(exist_ok=True)
    receipt(ROOT/"inputs.json",[Path(__file__),Path("S06_PROTOCOL.md"),Path("research/simulator.py"),
                               Path("debris/model.py"),Path("debris/fast_forecast.py")])
    rows = [scenario(angle,miss,103.25) for angle in (.1,30.,90.) for miss in (.1,1.,10.)]
    for r in rows:
        assert abs(r["tca_s"]-r["crossing"])<1e-4
        assert abs(r["range_m"]-r["offset_m"])<.001
        assert r["contact"]==(r["offset_m"]<=.5)
    for t,expected in ((-10.,0.),(250.,240.)):
        rows.append(scenario(30.,.1,t))
        assert rows[-1]["tca_s"]==expected
    save_csv(ROOT/"encounters.csv",rows)
    receipt(ROOT/"complete.json",[ROOT/"inputs.json",ROOT/"encounters.csv"])


if __name__=="__main__":
    main()
