"""S09a training and controlled domain sensitivity."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import torch
from debris.prepare import DAY,utc,atomic
from debris.model import R,elements,cartesian
from debris.run import prefix,context
from research.s07_orbit import ROOT as S07,OLD,data,g,receipt,read,load,save_csv,setup,label,rtn,log
from research.compiled_orbit import inputs,propagate
from research.s09_density import Density,quadrature,forecast

ROOT = Path("results/s09-v1")
DEST = ROOT/"physics"


def synthetic(peri,apo,arg):
    a,b = R+peri*1000,R+apo*1000
    e = (b-a)/(b+a)
    angle = np.deg2rad(arg)
    return np.array([2*a*b/(a+b),e*np.cos(angle),e*np.sin(angle),np.tan(np.deg2rad(48.)),0.,angle])


def run_one(row):
    k = row["id"]
    path = DEST/(k+".json")
    if path.exists():
        return read(path)
    net,weather = setup()
    simulated = row["cloud"]=="synthetic"
    if simulated:
        y = synthetic(row["peri"],row["apo"],row["arg"])
        origin = np.r_[utc("2009-03-15"),cartesian(torch.tensor(y)).numpy()]
        dt,areas = 30.*DAY,{"fixed":.02,"high":.10}
    else:
        x = data.track(row["cloud"],k)
        i = prefix(x)[0]
        j = label(x,i,30)
        origin = x[i]
        y = elements(torch.tensor(origin[1:7])).numpy()
        dt,areas = x[j,0]-origin[0],{"fixed":.02,"selector":float(row["area"])}
    env = context(weather,origin,dt,"persistence")
    args = inputs(net,env)
    density = Density(origin[0],weather,args[0],dt)
    ecc = np.hypot(y[1],y[2])
    base = dict(id=k,cloud=row["cloud"],peri=(y[0]/(1+ecc)-R)/1000,apo=(y[0]/(1-ecc)-R)/1000)
    impulse = dict(**base,**quadrature(y,density))
    scores = []
    for name,area in areas.items():
        modes = [("profile",60.),("geo",60.),("local",60.)]
        if simulated:
            modes.append(("local",30.))
        for mode,step in modes:
            z,diag = forecast(y,dt,area,args,density,mode,step,step*180)
            rec = dict(**base,area_mode=name,area=area,mode=mode,step=step,**diag)
            passed = diag["status"]=="ok"
            if passed:
                final = cartesian(torch.tensor(z)).numpy()
                rec["position"] = final[:3].tolist()
            if not simulated:
                rec["km"] = g.FAIL_KM
                if passed:
                    vec = rtn(final,x[j,1:7])
                    rec.update(km=np.linalg.norm(vec),along=vec[1])
            if mode=="profile":
                try:
                    ref = list(propagate(net,torch.tensor(origin[1:7]),env,area,
                                         [*range(DAY,int(dt),DAY),dt],60.))[-1].numpy()
                except ArithmeticError:
                    assert not passed
                else:
                    assert passed
                    rec["replay_m"] = np.linalg.norm(ref[:3]-final[:3])
                    assert rec["replay_m"]<.01
            scores.append(rec)
    result = dict(impulse=impulse,scores=scores)
    atomic(path,result)
    return result


def main():
    DEST.mkdir(parents=True,exist_ok=True)
    train = load(OLD/"train.csv")
    audit = load(S07/"orbit/audit.csv")
    assert len(train)==146 and {r["id"] for r in train}=={r["id"] for r in audit}
    rows = [r for r in audit if float(r["perigee"])<500]
    assert len(rows)==10
    files = [Path(__file__),Path("research/s09_density.py"),Path("S09_PROTOCOL.md"),
             OLD/"train.csv",S07/"orbit/audit.csv",data.CLEAN/"weather.json",
             *[data.CLEAN/(r["id"]+".npy") for r in rows],*Path("debris").glob("*.py"),
             *[Path("research")/(k+".py") for k in ("compiled_orbit","s07_orbit","s04_score","catalogue_reference")]]
    receipt(DEST/"inputs.json",files)
    for p,a,arg in [(280,2300,0)]+[(p,a,w) for p in (230,280,350) for a in (500,1000) for w in (0,90)]:
        rows.append(dict(id=f"sim-{p}-{a}-{arg}",cloud="synthetic",peri=p,apo=a,arg=arg))
    impulses,table = [],[]
    with ProcessPoolExecutor(5) as pool:
        for i,(row,result) in enumerate(zip(rows,pool.map(run_one,rows)),1):
            assert row["id"]==result["impulse"]["id"]
            impulses.append(result["impulse"])
            table.extend(result["scores"])
            if i%5==0:
                log(f"S09a1 {i}/23 physics checkpoints verified.")
    assert len(table)==164
    save_csv(DEST/"impulse.csv",impulses)
    save_csv(DEST/"trajectories.csv",[{k:v for k,v in r.items() if k!="position"} for r in table])
    receipt(DEST/"complete.json",[DEST/"inputs.json",DEST/"impulse.csv",DEST/"trajectories.csv",
                                  *[DEST/(r["id"]+".json") for r in rows]])
    log(f"S09a1 verified {len(table)} trajectories, {sum(r['status']!='ok' for r in table)} domain exits.")


if __name__=="__main__":
    main()
