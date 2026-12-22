"""Altitude-profile replacement, retaining the scalar run's random variates."""
from concurrent.futures import ProcessPoolExecutor
import json
import numpy as np
import torch
from research.cloud_cal_score import (FOLDS,event,BASE,Atmosphere,prepare_joint,Climate,load,
    gate,R,calibration,DRAWS,area_scatter,save_csv,H,step_counts,solve)
from research.cloud_alt_profile import OUT,PREV,atmospheres,ratio,series,estimate

@torch.no_grad()
def run(task):
    panel,fold = task
    torch.set_num_threads(1)
    rows = [r for r in json.loads((BASE/f"{panel}.json").read_text()) if event(r["cloud"])==fold]
    ids = [r["id"] for r in rows]
    env = Atmosphere()
    s,(j,f),x = prepare_joint(rows,env)
    env = Climate(env)
    nets,point = load(fold,ids)
    weight = gate(s,x,env,j)
    hp = R*(s[:,6]*(1-s[:,2])-1)
    def params(n):
        area,tau,start = n(*x)
        return torch.stack([area.log(),tau.log(),start,n.density(hp,env.drv[j])])
    controls = torch.stack([torch.lerp(params(a),params(b),weight) for a,b in zip(nets,point)])
    loga,logtau,initial,bias = controls.mean(0)
    days = env.days[j.numpy()]
    recent,long,measurement,spread,n,m = calibration(days)
    # Map inferred effective product onto an external density scale at issue.
    # Using the same offset for the future cancels exactly at issue.
    now,later = atmospheres(env,j)
    offset = ratio(s,env,now,j).log()
    future_offset = ratio(s,env,later,j).log()
    physical = loga+bias-offset
    low,high = series(PREV),series(OUT)
    bounds = {d:(estimate(low,d,28),estimate(high,d,28)) for d in np.unique(days)}
    rng = torch.Generator().manual_seed(818+FOLDS.index(fold))
    def noise(cols):
        return torch.randn(DRAWS,cols,dtype=s.dtype,generator=rng)
    pick = torch.arange(DRAWS)%5
    history = area_scatter(x)
    # Shared density errors per event, fragment-specific trend noise and
    # paired neural seeds. Same samples across horizons, no output conditioning.
    past = offset+measurement*noise(1)
    innovation = spread*noise(1)
    future = future_offset+innovation
    a,t,st,b = controls[pick].unbind(1)
    samples = a+b-past+history*noise(len(rows))
    drag = samples+innovation
    details = []
    def quant(mat):
        return torch.quantile(mat,mat.new_tensor([.1,.5,.9]),dim=0).numpy()
    for i,key in enumerate(ids):
        details.append(dict(id=key,cloud=rows[i]["cloud"],day=days[i],recent_n=int(n[i]),long_n=int(m[i]),
                            recent=float(offset[i].exp()),future=float(future_offset[i].exp()),
                            perigee=float(hp[i]),lower=bounds[days[i]][0][0],upper=bounds[days[i]][1][0],
                            higher_count=bounds[days[i]][1][-1],weight=float(weight[i]),
                            area=float(physical[i].exp()),sigma=float(history[i])))
    for label,mat in [("area",samples),("drag_area",samples+future),("density",future)]:
        for prob,values in zip((10,50,90),quant(mat.exp())):
            for r,v in zip(details,values):
                r[f"{label}_p{prob}"] = v
    save_csv(OUT/f"{panel}_{fold}_controls.csv",details)

    for h in H:
        k = np.array([i for i,r in enumerate(rows) if str(h) in r["targets"]])
        with np.load(BASE/f"{panel}_{h}d.npz") as data:
            lookup = {key:i for i,key in enumerate(data["ids"])}
            index = [lookup[ids[i]] for i in k]
            dt = s.new_tensor((data["times"][index]-np.array([rows[i]["times"][-1] for i in k]))/86400)
        steps = step_counts(panel)[h]
        def forecast(atm,area,count=steps):
            return solve(s[k],dt,atm,(j[k],f[k]),None,area[k].exp(),logtau[k].exp(),initial[k],count)
        with np.load(PREV/f"{panel}_{fold}_{h}.npz") as saved:
            assert np.array_equal(saved["index"],index)
            np.testing.assert_allclose(forecast(env,loga+bias-recent+long),saved["calibrated"],atol=1e-6)
        out = dict(profile=forecast(later,physical),refined=forecast(later,physical,steps*2),
                   frozen_ratio=forecast(env,physical+future_offset))
        states = []
        for chunk in range(0,DRAWS,5):
            batch = slice(chunk,chunk+5)
            ix = np.tile(k,5)
            def flat(y):
                return y[batch][:,k].flatten()
            z = solve(s[ix],dt.repeat(5),later,(j[ix],f[ix]),None,flat(drag).exp(),flat(t).exp(),flat(st),steps)
            states.append(z.reshape(5,len(k),8))
        np.savez(OUT/f"{panel}_{fold}_{h}.npz",index=index,draws=np.concatenate(states),**out)
        print(panel,fold,h,flush=True)


if __name__=="__main__":
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(run,[(p,f) for p in ("sync","original") for f in FOLDS]))
