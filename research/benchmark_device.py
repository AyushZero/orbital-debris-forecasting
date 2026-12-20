"""FP64 parity and timing on train-only fragments. No test labels used."""
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import torch
from research import full_train as f, cuda_batch as gpu

OUT = Path("results/device-v2")


def sample(pool):
    root = Path("results/full-preflight-v1")
    rows = [r for r in f.o.read(root/"inventory.json") if r["split"]=="train"]
    rows.sort(key=lambda r:f.rank(r["id"]))
    # Keep the timing batch representative, including short trajectories.
    chosen = rows[:32]
    exits = [r for r in rows if r["id"] in {"29717","29718","30457"} and r not in chosen]
    if exits:
        chosen[-len(exits):] = exits
    data = list(pool.map(f.prepare,[(root,r) for r in chosen]))
    return [(root,r,np.array(r["base"]),f.truth(r),True) for r in data]


def reference(job):
    root,r,p,_,grad = job
    return f.rollout(root,r,p,grad)


def values(jobs,results):
    return [f.loss_gradient(a,b,t,r["id"]) for (_,r,_,t,_),(a,b) in zip(jobs,results,strict=True)]


def parity(jobs,cpu,cuda):
    a,b = values(jobs,cpu),values(jobs,cuda)
    errors = []
    for job,(x,j),(y,k),v,w in zip(jobs,cpu,cuda,a,b,strict=True):
        good = np.isfinite(x).all(1)
        if not np.array_equal(good,np.isfinite(y).all(1)):
            raise ArithmeticError(f"Domain exit mismatch {job[1]['id']}")
        def relative(u,z):
            return float(np.linalg.norm((u-z)*f.SCALE)/max(1e-12,np.linalg.norm(u*f.SCALE)))
        errors.append(dict(id=job[1]["id"],failures=v[2],position_m=float(
            np.linalg.norm(x[good]-y[good],axis=1).max(initial=0)*1000),
            jacobian=relative(j[good],k[good]),loss=abs(v[0]-w[0]),gradient=relative(v[1],w[1])))
    limits = dict(position_m=1.,jacobian=.001,loss=.001,gradient=.001)
    worst = {k:max(r[k] for r in errors) for k in limits}
    passed = all(worst[k]<=limit for k,limit in limits.items())
    print("parity",passed,worst,flush=True)
    return dict(passed=passed,worst=worst,rows=errors)


def main():
    OUT.mkdir(exist_ok=True)
    torch.set_num_threads(1)
    with ProcessPoolExecutor(4) as pool:
        jobs = sample(pool)
        print("Training batch ready",flush=True)
        cp,kernel = gpu.backend()
        rng = np.random.default_rng(3050)
        perturbed = [(root,r,np.clip(p+f.SCALE*rng.uniform(-.8,.8,3),
                      [-np.inf,-np.inf,.002],[np.inf,np.inf,.2]),t,g)
                     for root,r,p,t,g in jobs]
        validation = [(*j[:-1],False) for j in jobs]
        report = dict(device=cp.cuda.runtime.getDeviceProperties(0)["name"].decode(),
                      kernel=f.digest(gpu.KERNEL),workers=4,examples=len(jobs))
        for name,work in (("train",jobs),("perturbed",perturbed),("validation",validation)):
            cpu = list(pool.map(reference,work))
            cuda = gpu.batch(work)
            report[name] = parity(work,cpu,cuda)
            f.atomic(OUT/"checks.json",report)
        # Repeat only for the validation throughput test (350 independent rows at runtime).
        for name,work in (("train",jobs),("validation",(validation*11)[:350])):
            for device in ("cpu","gpu"):
                times = []
                for _ in range(3 if name=="train" else 2):
                    start = time.perf_counter()
                    if device=="cpu":
                        list(pool.map(f.objective,work))
                    else:
                        values(work,gpu.batch(work))
                    times.append(time.perf_counter()-start)
                print(name,device,times,flush=True)
                report[name][device] = times
                f.atomic(OUT/'progress.json',report)
        report["gpu_pool_bytes"] = cp.get_default_memory_pool().total_bytes()
        f.atomic(OUT/"timing.json",report)


if __name__=="__main__":
    main()
