"""Cache expensive atmosphere and ephemeris calls outside the gradient tape."""
import numpy as np
import pymsis
import torch
from astropy.time import Time
from astropy.coordinates import get_body_barycentric
from astropy import units as u
from .prepare import DAY

HEIGHTS = np.arange(100, 2101, 50)


def drivers(weather, t, origin, mode):
    # Only completed UTC days are allowed in persistence mode.
    day = int(t//DAY)
    last = int(origin//DAY)-1
    if mode not in ("observed","persistence"):
        raise ValueError(mode)
    if mode == "persistence":
        day = int(origin//DAY)
    def get(d):
        return weather[min(last, d) if mode == "persistence" else d]
    flux = get(day-1)[0]
    avg = np.mean([get(d)[0] for d in range(day-81, day)])
    ap = get(day)[1]
    kp = get(day)[2:]
    return flux, avg, ap, *kp


def environment(weather, origin, duration, inclination, mode):
    # Hourly ephemerides. Daily zonal density profiles approximate orbital averaging.
    offsets = np.arange(0, duration+3601, 3600.)
    times = Time(origin+offsets, format="unix")
    earth = get_body_barycentric("earth", times)
    bodies = [(get_body_barycentric(b, times)-earth).xyz.to_value(u.m).T
              for b in ("sun","moon")]
    days = np.arange(int(origin//DAY), int((origin+duration)//DAY)+1)
    inputs = np.array([drivers(weather, d*DAY, origin, mode) for d in days])
    # Cross a latitude quadrature with four local times.
    phases = 2*np.pi*(np.arange(8)+.5)/8
    lat = np.degrees(np.arcsin(np.sin(inclination)*np.sin(phases)))
    i, j, k, l = np.indices((len(days), len(HEIGHTS), len(lat), 4)).reshape(4,-1)
    dates = days[i].astype("datetime64[D]").astype("datetime64[s]")
    rho = pymsis.calculate(dates, 90.*l, lat[k], HEIGHTS[j], f107s=inputs[i,0],
                            f107as=inputs[i,1], aps=np.repeat(inputs[i,2:3],7,axis=1),
                            version=2.0)[:,0].astype(float)
    profiles = np.log(rho.reshape(len(days),len(HEIGHTS),-1).mean(-1))
    if not np.isfinite(profiles).all():
        raise ValueError("invalid MSIS profile")
    last_kp = weather[int(origin//DAY)-1][-1]
    kp = np.r_[last_kp,inputs[:,3:].flatten()]
    if mode == "persistence":
        kp[:] = last_kp
    return (torch.tensor(np.hstack(bodies)), torch.tensor(profiles),
            torch.tensor(inputs[:,0]), torch.tensor(kp), origin % DAY)


def sample(env, t, height):
    bodies, profiles, flux, kp, start = env
    hour = int(t//3600)
    bv = bodies[hour]+(t/3600-hour)*(bodies[hour+1]-bodies[hour])
    day = min(int((t+start)//DAY),len(profiles)-1)
    slot = min(int((t+start)//10800)+1,len(kp)-1)
    z = ((height-100)/50).clamp(0,len(HEIGHTS)-1)
    idx = z.long().clamp(max=len(HEIGHTS)-2)
    row = profiles[day]
    log_rho = row[idx]+(z-idx)*(row[idx+1]-row[idx])
    features = torch.stack(((height-600)/400,(flux[day]-120)/80,kp[slot]/9,kp[slot-1]/9))
    return bv[:3], bv[3:], log_rho.exp(), features
