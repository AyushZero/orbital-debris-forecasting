"""Freeze S20 estimates on a paired synthetic stress grid."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import numpy as np
import torch
from research import s20_fit as base
from research.s20_fit import o, seal, EXTRA

ROOT = Path("results/s21-v1")
FIT = ROOT/"fit"
METHODS = ("coupled","wide","selected")
BLOCKS = [(h,m) for h in (350,550,800) for m in (.5,1.,2.,4.)]
CADENCE = {"daily":list(range(11)),"irregular":[0,2,5,6,10],"sparse":[0,6,10]}


def conditions(h,m):
    def case(name,group,rho=1.,future=1.,solar=1.,cadence="daily",draw=None):
        noise = np.zeros(2)
        if draw is not None:
            rng = np.random.default_rng([2121,h,int(2*m),draw])
            noise = rng.normal(size=2)*[1000.,20.]
        return dict(block=f"{h}_{m}",peri=h,physical=m,case=name,group=group,
                    rho=rho,future=future,pressure=solar,cadence=cadence,
                    noise_shift=noise[0],noise_dp=noise[1])
    yield case("clean","clean")
    for factor in (.5,2.):
        yield case(f"persistent_{factor}","persistent",factor,factor)
        yield case(f"reverted_{factor}","reverted",factor)
        yield case(f"solar_{factor}","solar",solar=factor)
    for c in ("irregular","sparse"):
        yield case(c,c,cadence=c)
    for j in range(4):
        yield case(f"noise_{j}","noise",draw=j)
    yield case("combined","combined",2.,1.,2.,"irregular",0)


def terminal(h):
    y = base.synthetic(h,h+200,0)
    return np.r_[base.utc("2009-03-15"),o.cartesian(torch.tensor(y)).numpy()]


def history(h,product,solar):
    start = terminal(h)
    t = np.arange(11)*float(o.DAY)
    x = np.tile(start,(11,1))
    x[:,0] += t-t[-1]
    env,w = base.environment(x,*base.setup())
    y = base.synthetic(h,h+200,0)
    states = o.reverse(y,t,base.AREA*solar,base.drag_env(env,product/solar),w)
    x[:,1:] = np.stack([o.cartesian(torch.tensor(s)).numpy() for s in states])
    return x


def observe(x,c):
    z = x[CADENCE[c["cadence"]]].copy()
    z[-1,1:] = o.adjust(z[-1,1:],c["noise_shift"],c["noise_dp"])
    return z


def estimate(x):
    inner = base.choose(x)
    info,params = base.fit(x)
    if info["status"]!="ok":
        inner["choice"] = "coupled"
    params["selected"] = params[inner["choice"]]
    return dict(**inner,**info),{m:params[m] for m in METHODS}


def one(block):
    h,m = block
    name = f"{h}_{m}"
    file = FIT/(name+".json")
    receipt = FIT/(name+".sha.json")
    if receipt.exists():
        o.g.verify(receipt)
        return o.read(file)
    daily,cache,rows = {},{},[]
    for c in conditions(h,m):
        key = m*c["rho"],c["pressure"]
        if key not in daily:
            daily[key] = history(h,*key)
        x = observe(daily[key],c)
        digest = sha256(x.tobytes()).hexdigest()
        if digest not in cache:
            cache[digest] = estimate(x)
        info,params = cache[digest]
        for method,(shift,dp,drag,solar) in params.items():
            rows.append(dict(**c,**info,history=digest,method=method,shift=shift,dp=dp,
                             drag=drag,solar=solar,physical_error=abs(drag-m),
                             effective_error=abs(drag-key[0])))
    o.atomic(file,rows)
    o.receipt(receipt,[FIT/"inputs.json",file])
    return rows


def check(rows):
    prior = {(int(r["peri"]),float(r["truth"]),r["method"]):r for r in
             o.load(base.ROOT/"synthetic/fit/choices.csv") if int(r["sign"])==0}
    products = {}
    controls = 0
    for r in rows:
        key = (r["peri"],r["physical"]*r["rho"],r["pressure"],r["cadence"],
               r["noise_shift"],r["noise_dp"],r["method"])
        value = tuple(r[k] for k in ("history","status","choice","shift","dp","drag","solar"))
        assert products.setdefault(key,value)==value
        if r["case"]=="clean":
            old = prior[r["peri"],r["physical"],r["method"]]
            assert all(r[k]==old[k] for k in ("status","choice"))
            np.testing.assert_allclose([r[k] for k in ("shift","dp","drag","solar")],
              [float(old[k]) for k in ("shift","dp","drag","solar")],rtol=1e-9,atol=1e-8)
            controls += 1
    assert controls==36 and len(rows)==504
    return len(products)//3


def main():
    FIT.mkdir(exist_ok=True,parents=True)
    paths = [base.ROOT/"synthetic/fit"/f"{s}.json" for s in ("inputs","complete")]
    paths.append(EXTRA/"locked.json")
    for p in paths:
        o.g.verify(p)
    seal(FIT/"inputs.json",paths+[Path(__file__),Path("S21_PROTOCOL.md"),Path(base.__file__)])
    with ProcessPoolExecutor(5) as pool:
        rows = sum(pool.map(one,BLOCKS),[])
    unique = check(rows)
    o.save_csv(FIT/"choices.csv",rows)
    seal(FIT/"complete.json",[FIT/"inputs.json",FIT/"choices.csv",*FIT.glob("*.sha.json")])
    o.log(f"S21a 168 cases locked, {unique} distinct input settings. Verified 36 S20 controls.")


if __name__=="__main__":
    main()
