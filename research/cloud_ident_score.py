"""Evaluate frozen controls without exposing post-issue supervision."""
from concurrent.futures import ProcessPoolExecutor
import json
import numpy as np
import torch
from research.cloud_ident_train import OUT,VARIANTS,FOLDS,model,event,SEEDS,WINDOWS
from research.cloud_phase_score import BASE,Atmosphere,Climate,prepare_joint,solve,step_counts


from research.cloud_ident_probe import restore,extended
from research.cloud_area import penalty
from research.cloud_density import R,AREA,forcing

CORRECTIONS = ("history","posterior")


def posterior(area,sigma=np.log(2)):
    """Log-scale posterior mean. Factor-two error is a sensitivity assumption."""
    grid = torch.linspace(np.log(.001),np.log(2.),801,dtype=area.dtype,device=area.device)
    ll = -.5*((area.log()[:,None]-grid)/sigma).square()
    return ((ll-penalty(grid.exp())).softmax(1)@grid).exp()


def exposure(s,index,x,env,density):
    # Freeze issue geometry across the short prefix. Integrate completed daily
    # profiles exactly over fractional days. No post-issue atmosphere.
    j,frac = index
    assert np.all(env.days[j.numpy()-15]==env.days[j.numpy()]-15)
    tokens,mask,_,raw,*_ = x
    age = tokens[:,:,0]*14
    drift = torch.sinh(tokens[:,:,1]*5)/1e5
    use = mask & (age>=3)
    total = torch.zeros_like(age)
    for k in range(16):
        duration = (age-frac[:,None]+1-k).clamp(0,1)
        if k==0:
            duration = torch.minimum(duration,frac[:,None])
        rate = forcing(s[:,6]*R,s[:,2],s[:,0].cos(),env,j-k,density)[0]
        total += duration*rate[:,None]
    estimates = -torch.log1p(-drift)*AREA/(3*total.clamp_min(1e-16))
    median = estimates.masked_fill(~use,torch.nan).nanmedian(1).values
    return torch.where(median>0,median,raw).clamp(.001,2.)


def high_exposure(s,x,env,j):
    """Fixed 180-day risk screen, common to every readout of one arc.

    Compare linear semimajor-axis loss to one local density scale height.
    This is a sensitivity indicator, not a predicted perigee or reentry.
    """
    hp = R*(s[:,6]*(1-s[:,2])-1)
    k = ((hp-100)/25).long().clamp(0,env.log.shape[1]-2)
    scale = 25/(env.log[j,k]-env.log[j,k+1])
    return 2*180*R*s[:,6]*x[5] >= scale


@torch.no_grad()
def score(task):
    panel,fold,variants = task
    torch.set_num_threads(1)
    env = extended()
    climate = Climate(env)
    rows = [r for r in json.loads((BASE/f"{panel}.json").read_text()) if event(r["cloud"])==fold]
    s,(j,f),x = prepare_joint(rows,env)
    for variant in variants:
        if variant=="hybrid":
            gate = high_exposure(s,x,climate,j)
            np.savez(OUT/f"{panel}_{fold}_gate.npz",ids=[r["id"] for r in rows],gate=gate)
            # Both candidates use the same initial state and solver. Select a
            # complete trajectory at issue, including failed predictions.
            from research.cloud_phase_score import restore as point_models
            point = point_models(fold,"point",[r["id"] for r in rows])
            params = torch.stack([torch.stack(net(*x),1) for net in point])
            for h in WINDOWS:
                files = [OUT/f"{panel}_{fold}_individual_{h}.npz"]
                from research.cloud_phase import OUT as previous
                files.append(previous/f"{panel}_{fold}_point_{h}.npz")
                k = [i for i,r in enumerate(rows) if str(h) in r["targets"]]
                with np.load(files[0]) as a, np.load(files[1]) as b:
                    assert np.array_equal(a["index"],b["index"])
                    with np.load(BASE/f"{panel}_{h}d.npz") as data:
                        assert data["ids"][a["index"]].tolist()==[rows[i]["id"] for i in k]
                    states = {key:np.where(gate[k,None].numpy(),b[key],a[key])
                              for key in a.files if key not in ("index","refined")}
                    if "refined" in a:
                        refined = a["refined"].copy()
                        sel = gate[k].numpy()
                        if sel.any():
                            idx = np.array(k)[sel]
                            with np.load(BASE/f"{panel}_{h}d.npz") as data:
                                t = data["times"][a["index"][sel]]
                            dt = s.new_tensor((t-np.array([rows[i]["times"][-1] for i in idx]))/86400)
                            refined[sel] = solve(s[idx],dt,climate,(j[idx],f[idx]),point,
                                                 params[:,idx],None,2*step_counts(panel)[h])
                        states["refined"] = refined
                    np.savez(OUT/f"{panel}_{fold}_hybrid_{h}.npz",index=a["index"],**states)
            continue
        if variant in CORRECTIONS:
            nets = restore(fold,rows)
        else:
            fit = json.loads((OUT/f"{fold}_{variant}.json").read_text())
            assert len(fit["nets"])==len(SEEDS) and set(fit["ids"]).isdisjoint(r["id"] for r in rows)
            nets = []
            for state in fit["nets"]:
                net = model(variant)
                net.load_state_dict({key:s.new_tensor(v) for key,v in state.items()})
                nets.append(net.eval())
        params = torch.stack([torch.stack(net(*x),1) for net in nets])
        if variant in CORRECTIONS:
            for i,net in enumerate(nets):
                a = exposure(s,(j,f),x,env,net.density)
                params[i,:,0] = posterior(a) if variant=="posterior" else a
        for h in WINDOWS:
            k = [i for i,r in enumerate(rows) if str(h) in r["targets"]]
            with np.load(BASE/f"{panel}_{h}d.npz") as old:
                lookup = {key:i for i,key in enumerate(old["ids"])}
                b = [lookup[rows[i]["id"]] for i in k]
                d = s.new_tensor((old["times"][b]-np.array([rows[i]["times"][-1] for i in k]))/86400)
            steps = step_counts(panel)[h]
            args = s[k],d,climate,(j[k],f[k])
            states = dict(ensemble=solve(*args,nets,params[:,k],None,steps))
            if h>=30:
                for seed,net in enumerate(nets):
                    states[f"seed{seed}"] = solve(*args,[net],params[seed:seed+1,k],None,steps)
                states["refined"] = solve(*args,nets,params[:,k],None,steps*2)
            np.savez(OUT/f"{panel}_{fold}_{variant}_{h}.npz",index=b,**states)
        print(panel,fold,variant,flush=True)


if __name__=="__main__":
    import sys
    variants = CORRECTIONS if "--corrections-only" in sys.argv else VARIANTS+CORRECTIONS+('hybrid',)
    if '--hybrid-only' in sys.argv:
        variants = ('hybrid',)
    with ProcessPoolExecutor(max_workers=4) as pool:
        list(pool.map(score,[(p,f,variants) for p in ("original","sync") for f in FOLDS]))
