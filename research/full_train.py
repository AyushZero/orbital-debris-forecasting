"""Run the archived four-cloud training study. See --help for the short pilot."""
import argparse
import csv
import hashlib
import json
import os
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import torch
from sgp4.api import Satrec
from debris.prepare import CLEAN, RAW, DAY, utc, atomic
from research import s20_fit as base
from research.s12_model import Encoder, FIXED, SCALE, EPS, solve, tensors, o
from research.s16_train import normalize
from research.s11_origin import fit, historical
from research.area2_data import features
from research.catalogue_reference import save_csv

HORIZONS = {1:.5, 3:1., 7:.5, 30:1.}
SEEDS = (41,42)
BATCH = 32
LOCK = Path("results/s22-v1/lock-v2")
SOURCES = sorted(RAW.glob("gp-annual-*.csv"))
FAIL = float(o.g.FAIL_KM)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rank(key):
    return hashlib.sha256(("full-v1/"+key).encode()).digest()


def matches(t,i):
    days = (t-t[i])/DAY
    out = {}
    for h,tol in HORIZONS.items():
        j = int(np.argmin(abs(days-h)))
        if j>i and abs(days[j]-h)<=tol:
            out[str(h)] = float(t[j])
    return out


def inventory():
    source = {r["id"] for r in base.records("source")}
    replay = {r["id"] for r in base.records("full")}
    blocked = set(o.read(LOCK/"blocked.json"))
    sealed = {r["id"] for r in o.read(LOCK/"ids.json")}
    assert len(sealed)==96 and sealed<=blocked and not sealed&(source|replay)
    rows,counts = [],Counter()
    for k,c in sorted(o.read(CLEAN/"index.json").items()):
        if k in blocked and k not in source|replay:
            counts["excluded"] += 1
            continue
        file = CLEAN/(k+".npy")
        x = np.load(file)
        prefix = o.prefix(x)
        if prefix is None:
            counts["short"] += 1
            continue
        i = prefix[0]
        targets = matches(x[:,0],i)
        if not targets:
            counts["missing"] += 1
            continue
        split = ("replay" if k in replay else "test" if c=="cosmos1408" else "train")
        rows.append(dict(id=k,cloud=c,split=split,n=int(i+1),origin=float(x[i,0]),
                         epochs=targets,sha=digest(file)))
    for c in ("fengyun","cosmos2251","iridium"):
        pool = sorted([r for r in rows if r["cloud"]==c and r["id"] not in source|replay],
                      key=lambda r:rank(r["id"]))
        for r in pool[:round(.15*len(pool))]:
            r["split"] = "validation"
    assert len(rows)==len({r["id"] for r in rows})
    assert not {r["id"] for r in rows}&sealed
    assert max(max(r["epochs"].values()) for r in rows if r["split"]!="test") < min(
        r["origin"] for r in rows if r["split"]=="test")
    print("Unavailable",dict(counts),flush=True)
    for split in ("train","validation","test","replay"):
        group = [r for r in rows if r["split"]==split]
        print(split,len(group),dict(Counter(r["cloud"] for r in group)),
              "labels",dict(Counter(h for r in group for h in r["epochs"])),flush=True)
    return rows


def split_rows(rows,pilot):
    if not pilot:
        return rows
    train = sorted((r for r in rows if r["split"]=="train" and "30" in r["epochs"]),
                   key=lambda r:rank(r["id"]))
    # The smoke test exercises all code paths on training objects only.
    chosen = [dict(r) for r in train[:12]]
    for r,s in zip(chosen,["train"]*8+["validation"]*2+["test","replay"]):
        r["split"] = s
    return chosen


def extract(rows,root):
    wanted = {}
    for r in rows:
        k = r["id"]
        if not (root/"tle"/(k+".json")).exists():
            x = np.load(CLEAN/(k+".npy"))[:r["n"]]
            wanted[k] = dict.fromkeys(x[:,0])
    if not wanted:
        return
    for file in SOURCES:
        with file.open(encoding="utf-8-sig",newline="") as f:
            for row in csv.DictReader(f):
                k = row["NORAD_CAT_ID"]
                if k not in wanted:
                    continue
                t = utc(row["EPOCH"])
                if t in wanted[k] and wanted[k][t] is None:
                    wanted[k][t] = [row["TLE_LINE1"],row["TLE_LINE2"]]
    for k,values in wanted.items():
        if not all(values.values()):
            raise ValueError(f"Missing prefix TLE for {k}")
        atomic(root/"tle"/(k+".json"),list(values.values()))


def prefix_data(root,r):
    k = r["id"]
    x = np.load(CLEAN/(k+".npy"))[:r["n"]]
    pairs = o.read(root/"tle"/(k+".json"))
    sats = {t:Satrec.twoline2rv(a,b) for t,(a,b) in zip(x[:,0],pairs,strict=True)}
    assert all(s.satnum==int(k) for s in sats.values()) and x[-1,0]==r["origin"]
    np.testing.assert_allclose([s.bstar for s in sats.values()],x[:,7],atol=1e-13,rtol=1e-10)
    return x,sats


def prepare(job):
    root,r = job
    k = r["id"]
    dest = root/"prepared"/(k+".json")
    cache = dest.with_suffix(".npz")
    if dest.exists():
        f = o.read(dest)
        if digest(cache)!=f["environment"]:
            raise ValueError(f"Damaged environment {k}")
        return f
    x,sats = prefix_data(root,r)
    net,weather = base.setup()
    f = features(sats,weather)
    status,_,area,d = fit(x,x[:,0]-x[0,0],o.inputs(net,historical(x,weather)))
    p = [float(d[0]),float(d[1]),float(area)]
    env = o.inputs(net,o.context(weather,x[-1],31*DAY,"persistence"))[0]
    tmp = cache.with_suffix(".tmp.npz")
    np.savez(tmp,*env)
    tmp.replace(cache)
    f.update(**r,base=p,status=status,start=x[-1,1:7].tolist(),environment=digest(cache))
    f["context"] += p+[int(status=="ok")]
    atomic(dest,f)
    return f


def truth(r):
    x = np.load(CLEAN/(r["id"]+".npy"))
    epochs = np.array(list(r["epochs"].values()))
    indices = np.searchsorted(x[:,0],epochs)
    np.testing.assert_array_equal(x[indices,0],epochs)
    return x[indices,1:4]/1000


def rollout(root,r,p,grad=False,drag=None):
    with np.load(root/"prepared"/(r["id"]+".npz")) as data:
        env = (*[data[f"arr_{j}"] for j in range(4)],data["arr_4"].item())
    if drag is not None:
        env = base.drag_env(env,drag/p[2])
    start = np.array(r["start"])
    y = o.elements(torch.tensor(start)).numpy()
    times = np.array(list(r["epochs"].values()))-r["origin"]
    assert 0<times[0]<=times[-1]<=31*DAY and np.all(np.diff(times)>0)
    jac = np.zeros((len(times),3,3))
    for col in (range(3) if grad else [None]):
        z = y.astype(complex)
        params = np.array(p,dtype=complex)
        if grad:
            params[col] += 1j*EPS
        z[5] += params[0]/np.linalg.norm(start[:3])
        z[0] += params[1]
        states = solve(z,times,params[2],env,FIXED)
        positions = np.stack([o.cartesian(torch.from_numpy(s)).numpy()[:3] for s in states])/1000
        if grad:
            jac[:,:,col] = positions.imag/EPS
    return positions.real.copy(),jac


def objective(job):
    root,r,p,target,grad = job
    pos,jac = rollout(root,r,p,grad)
    return loss_gradient(pos,jac,target,r['id'])


def loss_gradient(pos,jac,target,key):
    mask = np.isfinite(pos).all(1)
    err = pos[mask]-target[mask]
    sq = np.sum(err**2,axis=1)
    failures = int(sum(~mask))
    loss = (np.log1p(sq).sum()+failures*np.log1p(FAIL**2))/len(target)
    derivative = np.einsum("ij,ijk->k",2*err/(1+sq[:,None]),jac[mask])/len(target)
    if not np.isfinite(derivative).all() or not np.isfinite(loss):
        raise ArithmeticError(key)
    return loss,derivative,failures


def physical(params,u):
    raw = torch.as_tensor(params,dtype=torch.double)+u*torch.from_numpy(SCALE)
    return torch.cat((raw[:,:2],raw[:,2:].clamp(.002,.2)),1)


def save_state(path,state):
    tmp = path.with_suffix(".tmp")
    torch.save(state,tmp)
    tmp.replace(path)


def select_devices(mode,workers):
    """Choose only measured, accuracy-checked accelerations on this computer."""
    cpu = dict(training="cpu",validation="cpu")
    path = Path("results/device-v2/timing.json")
    if mode=="cpu" or not path.exists():
        return cpu
    from research import cuda_batch as gpu
    report = o.read(path)
    if (report["kernel"]!=digest(gpu.KERNEL) or report["workers"]!=workers or
        not all(report[k]["passed"] for k in ("train","perturbed","validation"))):
        return cpu
    choices = {}
    for phase,key in (("training","train"),("validation","validation")):
        times = report[key]
        choices[phase] = "cuda" if np.median(times["gpu"])<.9*np.median(times["cpu"]) else "cpu"
    if "cuda" in choices.values():
        try:
            cp,_ = gpu.backend()
            if cp.cuda.runtime.getDeviceProperties(0)["name"].decode()!=report["device"]:
                return cpu
        except Exception as exc:
            print("CUDA unavailable, using CPU:",exc,flush=True)
            return cpu
    return choices


def evaluate_batch(pool,jobs,device):
    if device=="cpu":
        return list(pool.map(objective,jobs))
    from research.cuda_batch import batch
    return [loss_gradient(pos,jac,t,r["id"]) for (_,r,_,t,_),(pos,jac)
            in zip(jobs,batch(jobs),strict=True)]



def train(root,pool,train_rows,val_rows,seed,pilot,devices=None):
    folder = root/f"seed-{seed}"
    folder.mkdir(exist_ok=True)
    rows = train_rows+val_rows
    n = len(train_rows)
    x,norm = tensors(rows,list(range(n)))
    labels = [truth(r) for r in rows]
    params = np.array([r["base"] for r in rows])
    torch.manual_seed(seed)
    net = Encoder("joint")
    opt = torch.optim.AdamW(net.parameters(),lr=.001,weight_decay=.01)
    history = []
    path = folder/"resume.pt"
    if path.exists():
        state = torch.load(path,map_location="cpu",weights_only=True)
        assert state["norm"]==norm and state["seed"]==seed
        net.load_state_dict(state["model"])
        opt.load_state_dict(state["optimizer"])
        history = state["history"]
    best = lambda: int(np.argmin([h["validation"] for h in history]))+1
    for epoch in range(len(history)+1, (1 if pilot else 12)+1):
        if history and len(history)-best()>=3:
            break
        start = time.monotonic()
        summary = dict(epoch=epoch)
        for name,indices in (("training",np.random.default_rng([seed,epoch]).permutation(n)),
                             ("validation",np.arange(n,len(rows)))):
            learning = name=="training"
            net.train(learning)
            total = failures = 0
            device = devices[name] if devices else "cpu"
            size = len(indices) if not learning and device=="cuda" else BATCH
            for j in range(0,len(indices),size):
                idx = indices[j:j+size]
                with torch.set_grad_enabled(learning):
                    u = torch.cat([net(*(a[chunk] for a in x))
                                   for chunk in np.array_split(idx,np.arange(BATCH,len(idx),BATCH))])
                    p = physical(params[idx],u)
                    jobs = [(root,rows[i],v,labels[i],learning)
                            for i,v in zip(idx,p.detach().numpy())]
                    values = evaluate_batch(pool,jobs,device)
                    total += sum(a for a,_,_ in values)
                    failures += sum(c for _,_,c in values)
                    if learning:
                        # Vector-Jacobian product through RK4, plus the correction prior.
                        g = torch.from_numpy(np.stack([b for _,b,_ in values]))
                        opt.zero_grad()
                        ((g*p).sum(1)+.01*u.square().sum(1)).mean().backward()
                        torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
                        opt.step()
                if j%(10*BATCH)==0:
                    print(seed,epoch,name,j+len(idx),"/",len(indices),flush=True)
            summary[name] = float(total/len(indices))
            summary[name+"_failures"] = failures
        summary["seconds"] = time.monotonic()-start
        history.append(summary)
        state = dict(seed=seed,norm=norm,history=history,model=net.state_dict(),
                     optimizer=opt.state_dict())
        save_state(folder/f"epoch-{epoch}.pt",state)
        save_state(path,state)
        print(seed,summary,flush=True)
    save_csv(folder/"history.csv",history)
    checkpoint = folder/f"epoch-{best()}.pt"
    state = torch.load(checkpoint,map_location="cpu",weights_only=True)
    return dict(seed=seed,epoch=best(),norm=norm,sha=digest(checkpoint),
                weights={k:v.tolist() for k,v in state["model"].items()})


@torch.no_grad()
def corrections(rows,models):
    estimates = []
    for m in models:
        model = Encoder("joint").eval()
        model.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in m["weights"].items()})
        u = model(*normalize(rows,m["norm"]))
        estimates.append(physical([r["base"] for r in rows],u).numpy())
    return np.mean(estimates,axis=0)


def forecast(job):
    from research.accuracy_compare import reference, clone, predict, BUNDLE
    from research.sgp4_states import features as reference_features
    root,r,new,old = job
    dest = root/"predictions"/(r["id"]+".json")
    if dest.exists():
        return o.read(dest)
    x,sats = prefix_data(root,r)
    sat = sats[r["origin"]]
    smoothed = clone(sat,float(np.median(x[:,7])))
    ref = reference_features(x,sat,{str(d):v for d,v in base.setup()[1].items()})
    coupled = r["base"]
    params = dict(full=new,coupled=coupled,s13=old if r["status"]=="ok" else coupled)
    positions = {m:rollout(root,r,p)[0] for m,p in params.items()}
    positions["selector"] = positions["coupled"]
    if r["status"]=="ok" and base.choose(x)["choice"]=="wide":
        info,choices = base.fit(x)
        if info["status"]=="ok":
            shift,dp,drag,solar = choices["wide"]
            positions["selector"] = rollout(root,r,[shift,dp,solar*base.AREA],drag=drag*base.AREA)[0]
    output = []
    bundle = o.read(BUNDLE)
    for i,(h,epoch) in enumerate(r["epochs"].items()):
        pos = {m:a[i].tolist() if np.isfinite(a[i]).all() else None for m,a in positions.items()}
        p,code = reference(sat,epoch)
        pos["sgp4"] = None if code else p[:3].tolist()
        if h in ("7","30"):
            pos.update(bounded=None,bounded_hybrid=None)
            if not code:
                s,err = reference(smoothed,epoch)
                item = dict(**ref,actual_days=(epoch-r["origin"])/DAY,ode=pos["coupled"])
                for name,state in (("base",p),("smooth",p if err else s)):
                    item.update({name+"_"+a:b for a,b in zip("xyzuvw",state)})
                for m,physics in (("bounded",False),("bounded_hybrid",True)):
                    pos[m] = predict([item],bundle,physics)[0].tolist()
        output.append(dict(id=r["id"],cloud=r["cloud"],split=r["split"],horizon=h,
                           epoch=epoch,fit=r["status"],sgp4_code=code,positions=pos))
    atomic(dest,output)
    return output


def score(root,rows,predictions):
    individual = []
    for r,items in zip(rows,predictions,strict=True):
        for item,target in zip(items,truth(r),strict=True):
            assert item["id"]==r["id"] and item["epoch"]==r["epochs"][item["horizon"]]
            meta = {k:v for k,v in item.items() if k!="positions"}
            for method,pos in item["positions"].items():
                error = FAIL if pos is None else np.linalg.norm(np.array(pos)-target)
                individual.append(dict(**meta,method=method,km=error,failed=int(pos is None)))
    save_csv(root/"individual.csv",individual)
    summary = []
    for split in ("test","replay"):
        for h in ("1","3","7","30"):
            selected = [r for r in individual if r["split"]==split and r["horizon"]==h]
            if not selected:
                continue
            groups = {m:[r for r in selected if r["method"]==m] for m in sorted({r["method"] for r in selected})}
            ours = np.array([r["km"] for r in groups["full"]])
            clouds = np.array([r["cloud"] for r in groups["full"]])
            for m,group in groups.items():
                assert [r["id"] for r in group]==[r["id"] for r in groups["full"]]
                a = np.array([r["km"] for r in group])
                rng = np.random.default_rng(4142)
                dist = []
                for _ in range(100):
                    ix = np.hstack([rng.choice(np.flatnonzero(clouds==c),(100,int(sum(clouds==c))))
                                    for c in sorted(set(clouds))])
                    dist.extend(np.median(ours[ix],axis=1)-np.median(a[ix],axis=1))
                lo,hi = np.quantile(dist,[.025,.975])
                summary.append(dict(split=split,horizon=h,method=m,n=len(a),median_km=np.median(a),
                    mean_km=a.mean(),p90_km=np.quantile(a,.9),failures=sum(r["failed"] for r in group),
                    completed_extremes=sum(r["km"]>10000 and not r["failed"] for r in group),
                    full_minus_method=np.median(ours)-np.median(a),low95=lo,high95=hi,
                    full_wins=int(sum(ours<a)),ties=int(sum(ours==a))))
                print(split,h,m,len(a),round(float(np.median(a)),3),flush=True)
    save_csv(root/"summary.csv",summary)


def lock(path,payload):
    if path.exists():
        if o.read(path)!=payload:
            raise RuntimeError(f"Inputs changed, refusing to overwrite {path}")
    else:
        atomic(path,payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot",action="store_true",help="12 training IDs only, separate output")
    parser.add_argument("--workers",type=int,default=4)
    parser.add_argument('--device',choices=('auto','cpu'),default='auto')
    args = parser.parse_args()
    if not 1<=args.workers<=12:
        parser.error("Use 1 to 12 workers")
    torch.set_num_threads(1)
    root = Path("results")/("full-pilot-v1" if args.pilot else "full-train-v1")
    for folder in ("tle","prepared","predictions"):
        (root/folder).mkdir(parents=True,exist_ok=True)
    if (root/"complete.json").exists():
        for name,value in o.read(root/"complete.json").items():
            if digest(root/name)!=value:
                raise RuntimeError(f"Result hash mismatch: {name}")
        print("Already complete. Verified",root/"summary.csv")
        return
    start = time.monotonic()
    print("Checking source archive and split. This may take a few minutes.",flush=True)
    files = [*SOURCES,CLEAN/"weather.json",CLEAN/"index.json",LOCK/"ids.json",LOCK/"blocked.json",
             Path("examples/s13_inference.json"),Path("examples/phase_guard.json"),
             *sorted(Path("debris").glob("*.py")),*sorted(Path("research").glob("*.py"))]
    devices = select_devices(args.device,args.workers)
    print('Orbit solver devices',devices,flush=True)
    if 'cuda' in devices.values():
        files.append(Path('research/orbit_cuda.cu'))
    config = dict(devices=devices,files={p.as_posix():digest(p) for p in files},pilot=args.pilot,
                  batch=BATCH,seeds=list(SEEDS),epochs=1 if args.pilot else 12,
                  patience=3,lr=.001,penalty=FAIL,torch=str(torch.__version__),numpy=np.__version__)
    lock(root/"config.json",config)
    rows = split_rows(inventory(),args.pilot)
    lock(root/"split.json",rows)
    extract(rows,root)
    with ProcessPoolExecutor(args.workers) as pool:
        features_by_split = {}
        for split in ("train","validation","test","replay"):
            if split=="test":
                models = [train(root,pool,features_by_split["train"],features_by_split["validation"],
                                seed,args.pilot,devices) for seed in SEEDS]
                lock(root/"frozen.json",models)
                print("Frozen validation-selected models. Beginning evaluation.",flush=True)
            subset = [r for r in rows if r["split"]==split]
            prepared = []
            for f in pool.map(prepare,[(root,r) for r in subset]):
                prepared.append(f)
                if len(prepared)%50==0 or len(prepared)==len(subset):
                    print("Prepared",split,len(prepared),"/",len(subset),flush=True)
            features_by_split[split] = prepared
        evaluation = features_by_split["test"]+features_by_split["replay"]
        frozen = o.read(root/"frozen.json")
        old = o.read(Path("examples/s13_inference.json"))
        prior = [dict(norm=old["norm"],weights=old[k]) for k in ("12","13")]
        new,old_params = corrections(evaluation,frozen),corrections(evaluation,prior)
        lock(root/"parameters.json",[dict(id=r["id"],full=a.tolist(),s13=b.tolist())
                                     for r,a,b in zip(evaluation,new,old_params)])
        predicted = []
        for part in pool.map(forecast,[(root,*v) for v in zip(evaluation,new,old_params)]):
            predicted.append(part)
            if len(predicted)%25==0:
                print("Forecast",len(predicted),"/",len(evaluation),flush=True)
    lock(root/"predictions.json",predicted)
    score(root,evaluation,predicted)
    outputs = [root/name for name in ("config.json","split.json","frozen.json","parameters.json",
                                      "predictions.json","individual.csv","summary.csv")]
    outputs.extend(root.glob("seed-*/*.pt"))
    outputs.extend(root.glob("seed-*/history.csv"))
    lock(root/"complete.json",{p.relative_to(root).as_posix():digest(p) for p in outputs})
    print("Complete",root/"summary.csv","elapsed seconds",round(time.monotonic()-start))


if __name__=="__main__":
    main()
