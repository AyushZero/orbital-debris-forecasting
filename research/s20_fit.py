"""S20 closed-history fit with independent drag and solar coefficients."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import sys
import numpy as np
import torch
from scipy.optimize import lsq_linear
from research.s10_fit import o, AREA, environment, synthetic, utc, design
from research.s15_data import EXTRA, CUT
from research.s18_train import seal
from research.s19_replay import DATA, integrate

ROOT = Path("results/s20-v1")
METHODS = ("raw","state","coupled","matched","extended","wide","selected")
OLD = Path("results/s10-v1/dev")


@lru_cache(None)
def setup():
    torch.set_num_threads(1)
    return o.setup()


def drag_env(env,mult):
    assert mult>0
    return (env[0],env[1]+np.log(mult),*env[2:])


def split(x):
    return x[x[:,0]<=x[-1,0]-2*o.DAY]


def solve(J,b,sd,upper):
    scales = np.array([1000.,20.,sd])
    A = np.vstack([J*scales/2000,np.eye(3)])
    sol = lsq_linear(A,np.r_[-b/2000,np.zeros(3)],
                     bounds=([-3.,-3.,-.9/sd],[3.,3.,(upper-1)/sd]),method="bvls")
    if not sol.success:
        raise ArithmeticError(sol.message)
    return sol.x*scales


def projection(J):
    state,drag = J[:,:2],J[:,2]
    rem = drag-state@np.linalg.lstsq(state,drag,rcond=None)[0]
    return float(np.linalg.norm(rem))


def fit(x):
    params = {m:[0.,0.,1.,1.] for m in METHODS[:-1]}
    info = dict(status="sparse",support_m=None,n=len(x))
    if len(x)<4 or x[-1,0]-x[0,0]<5*o.DAY:
        return info,params
    t = x[:,0]-x[0,0]
    env,weights = environment(x,*setup())
    status,pair = design(x,t,AREA,(env,weights),True)
    info["status"] = status
    if pair is None:
        return info,params
    J,b = pair
    for name,cols in (("state",[0,1]),("coupled",[0,1,2])):
        shift,dp,da = o.solve(J,b,AREA,cols)
        params[name] = [shift,dp,1+da,1+da]
    y = o.elements(torch.tensor(x[-1,1:7])).numpy()
    try:
        states = o.reverse(y,t,AREA,drag_env(env,1.01),weights)
    except ArithmeticError:
        info["status"] = "derivative"
        for m in ("matched","extended","wide"):
            params[m] = params["state"]
        return info,params
    pos = np.stack([o.cartesian(torch.tensor(s)).numpy()[:3] for s in states])
    J[:,2] = (o.phase(pos,x,True)[0]-b)/.01
    assert np.isfinite(J).all()
    info["support_m"] = projection(J)
    for m,sd,cap in (("matched",.5,2.5),("extended",.5,5.),("wide",2.,5.)):
        shift,dp,da = solve(J,b,sd,cap)
        params[m] = [shift,dp,1+da,1.]
    return info,params


def forecast(start,dt,params):
    net,weather = setup()
    env,weights = o.inputs(net,o.context(weather,start,dt,"persistence"))
    result = {}
    for name,(shift,dp,drag,solar) in params.items():
        initial = start[1:7]
        if shift or dp:
            initial = o.adjust(initial,shift,dp)
        y = o.elements(torch.tensor(initial)).numpy()
        try:
            end = integrate(y,0.,dt,60.,AREA*solar,drag_env(env,drag/solar),weights,False)[0]
            result[name] = o.cartesian(torch.tensor(end)).numpy()
        except ArithmeticError:
            result[name] = None
    return result


def error(pred,target):
    return o.g.FAIL_KM if pred is None else np.linalg.norm(o.rtn(pred,target[1:7]))


def choose(x):
    prior = split(x)
    info,p = fit(prior)
    d = dict(inner=info["status"],inner_n=len(prior),inner_end=None,
             inner_coupled=None,inner_wide=None,choice="coupled")
    if info["status"]=="ok":
        d["inner_end"] = prior[-1,0]
        preds = forecast(prior[-1],x[-1,0]-prior[-1,0],{m:p[m] for m in ("coupled","wide")})
        c,w = (error(preds[m],x[-1]) for m in ("coupled","wide"))
        d.update(inner_coupled=c,inner_wide=w)
        if w<c and preds["wide"] is not None:
            d["choice"] = "wide"
    return d


def fixture(h,m,sign):
    t = np.arange(11)*float(o.DAY)
    y = synthetic(h,h+200,0)
    state = o.cartesian(torch.tensor(y)).numpy()
    x = np.column_stack((utc("2009-03-15")+t-t[-1],np.tile(state,(11,1))))
    env,weights = environment(x,*setup())
    states = o.reverse(y,t,AREA,drag_env(env,m),weights)
    x[:,1:] = np.stack([o.cartesian(torch.tensor(s)).numpy() for s in states])
    x[-1,1:] = o.adjust(state,1000*sign,20*sign)
    return x


def records(panel):
    if panel=="synthetic":
        return [dict(panel=panel,id=f"{h}_{m}_{s}",cloud="synthetic",peri=h,truth=m,sign=s)
                for h in (350,550,800) for m in (.5,1.,2.,4.) for s in (-1,0,1)]
    source = panel=="source"
    assert panel in ("source","collision","full")
    rows = [dict(panel=panel,id=r["id"],cloud=r["cloud"],group="original")
            for r in o.load(DATA/"split.csv") if (r["cloud"]=="fengyun")==source]
    if source:
        rows += [dict(panel=panel,id=r["id"],cloud="fengyun",group=r["arm"])
                 for r in o.load(EXTRA/"selection.csv")]
    ids = {r["id"] for r in rows}
    assert len(ids)==len(rows)==(85 if source else 105)
    assert ids<=set(o.read(EXTRA/"blocked.json"))
    return rows


def prefix(r):
    x = np.load(o.data.CLEAN/(r["id"]+".npy"))
    if r["group"]!="original":
        x = x[x[:,0]<CUT]
    return x[:o.prefix(x)[0]+1]


def one(r):
    k,panel = r["id"],r["panel"]
    folder = ROOT/panel/"fit"
    path = folder/(k+".json")
    receipt = folder/(k+".sha.json")
    if receipt.exists():
        o.g.verify(receipt)
        return o.read(path)
    if panel=="synthetic":
        x = fixture(r["peri"],r["truth"],r["sign"])
    else:
        x = prefix(r)
        if panel!="full":
            x = split(x)
    assert len(x)
    inner = choose(x)
    info,params = fit(x)
    if info["status"]!="ok":
        inner["choice"] = "coupled"
    params["selected"] = params[inner["choice"]]
    rows = [dict(**r,**info,**inner,origin=x[-1,0],method=m,shift=a,dp=b,drag=c,solar=d)
            for m,(a,b,c,d) in params.items()]
    o.atomic(path,rows)
    o.receipt(receipt,[folder/"inputs.json",path])
    return rows


def main(panel):
    folder = ROOT/panel/"fit"
    folder.mkdir(parents=True,exist_ok=True)
    files = [EXTRA/"locked.json",DATA/"complete.json",OLD/"complete.json"]
    for p in files:
        o.g.verify(p)
    rows = records(panel)
    inputs = [Path(__file__),Path("S20_PROTOCOL.md"),o.data.CLEAN/"weather.json",
              *Path("debris").glob("*.py"),*[Path("research")/(m+".py") for m in
              ("s09_arcs","s10_fit","s09_physics","s07_orbit","s04g_state","compiled_orbit")]]
    if panel!="synthetic":
        inputs.extend(o.data.CLEAN/(r["id"]+".npy") for r in rows)
    seal(folder/"inputs.json",files+inputs)
    with ProcessPoolExecutor(5) as pool:
        results = list(pool.map(one,rows))
    o.save_csv(folder/"choices.csv",sum(results,[]))
    seal(folder/"complete.json",[folder/"inputs.json",folder/"choices.csv",
                                *[folder/(r["id"]+".sha.json") for r in rows]])
    o.log(f"S20 {panel} locked {len(rows)} prefix decisions.")


if __name__=="__main__":
    main(sys.argv[1])
