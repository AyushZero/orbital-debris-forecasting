"""Height-dependent MSIS bias with two independent satellite tracks per era."""
import csv
from copy import copy
import numpy as np
import torch
from research.cloud_calibration import OUT as PREV,baseline
from research.cloud_alt_data import OUT
from research.cloud_density import R,forcing,HEIGHTS
from research.cloud_panel import save_csv


def series(folder):
    with (folder/"daily.csv").open() as f:
        rows = list(csv.DictReader(f))
    return np.array([[float(r[k]) for r in rows] for k in ("day","height","log_ratio")])


def estimate(data,day,window):
    t,h,r = data
    use = (t>=day-window-1)&(t<day-1)
    med,std,n = baseline(t,r,day,window)
    return np.median(h[use]) if n else np.nan,med,std,n


def profile(grid,low,high):
    # Constant nearest correction outside the reference heights.
    a,u,_,n = low
    b,v,_,m = high
    if n<3:
        raise ValueError("missing lower reference")
    if m<3 or not b>a+10:
        return np.full_like(grid,u,dtype=float)
    return np.interp(grid,[a,b],[u,v])


def atmospheres(env,j):
    lower,higher = series(PREV),series(OUT)
    unique = torch.unique(j)
    days = env.days[unique.numpy()]
    output = []
    for window in (28,84):
        low = [estimate(lower,day,window) for day in days]
        high = [estimate(higher,day,window) for day in days]
        delta = np.array([profile(HEIGHTS,a,b) for a,b in zip(low,high)])
        variant = copy(env)
        variant.log = env.log.clone()
        variant.log[unique] += torch.from_numpy(delta)
        assert (variant.log[unique].diff(dim=1)<0).all()
        output.append(variant)
    return output


def ratio(s,env,adjusted,j):
    args = s[:,6]*R,s[:,2],s[:,0].cos()
    return forcing(*args,adjusted,j)[0]/forcing(*args,env,j)[0]


def diagnose():
    lower,higher = series(PREV),series(OUT)
    records = []
    for day,height,value in higher.T:
        low,high = estimate(lower,day,28),estimate(higher,day,28)
        if low[-1]<3 or high[-1]<3 or high[0]<=low[0]+10:
            continue
        new = profile(np.array([height]),low,high)[0]
        records.append(dict(day=int(day),source="GRACE-A" if day<18000 else "Swarm-B",
            lower_km=low[0],upper_km=high[0],actual=value,scalar=low[1],paired=new))
    save_csv(OUT/"check_density.csv",records)


if __name__=="__main__":
    diagnose()
