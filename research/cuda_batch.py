"""Optional FP64 batched CUDA integration with host-side Cartesian readouts."""
from functools import lru_cache
import os
from pathlib import Path
import sys
import numpy as np
import torch
from debris.model import elements, cartesian

KERNEL = Path(__file__).with_name("orbit_cuda.cu")
DLLS = []


@lru_cache(None)
def backend():
    deps = KERNEL.resolve().parents[1]/".gpu"
    if deps.is_dir():
        sys.path.append(str(deps))
        runtime = deps/"nvidia/cuda_runtime"
        paths = [runtime/"bin",deps/"nvidia/cuda_nvrtc/bin"]
        os.environ["CUDA_PATH"] = str(runtime)
        os.environ["PATH"] = os.pathsep.join([*map(str,paths),os.environ["PATH"]])
        if os.name=="nt":
            DLLS.extend(os.add_dll_directory(str(p)) for p in paths)
        os.environ["CUPY_CACHE_DIR"] = str(deps/"cache")
    import cupy as cp
    kernel = cp.RawKernel(KERNEL.read_text(),"propagate",options=("--std=c++14","--fmad=false"))
    kernel.compile()
    return cp,kernel


@lru_cache(maxsize=3072)
def initial(root,key,start):
    with np.load(root/"prepared"/(key+".npz")) as a:
        bodies,profiles = a["arr_0"],a["arr_1"]
        if bodies.shape!=(746,6) or profiles.shape!=(32,41):
            raise ValueError("Expected a full 31-day environment")
        env = np.r_[a["arr_4"].item(),bodies.ravel(),profiles.ravel()]
    return env,elements(torch.tensor(start,dtype=torch.double)).numpy(),1/np.linalg.norm(start[:3])


def batch(jobs):
    cp,kernel = backend()
    n = len(jobs)
    cols = 3 if jobs[0][-1] else 1
    data = np.full((n,12),-1.)
    environments = []
    for i,(root,r,p,_,grad) in enumerate(jobs):
        env,y,inv = initial(root,r["id"],tuple(r["start"]))
        times = np.array(list(r["epochs"].values()))-r["origin"]
        if not (0<len(times)<=4 and times.min()>0 and times.max()<=31*86400 and
                np.all(np.diff(times)>0) and grad==(cols==3)):
            raise ValueError("Invalid CUDA batch")
        environments.append(env)
        data[i,:6] = y
        data[i,0] += p[1]
        data[i,5] += p[0]*inv
        data[i,6:8] = p[2],inv
        data[i,8:8+len(times)] = times
    envs,params = cp.asarray(np.stack(environments)),cp.asarray(data)
    cache = cp.empty((n,cols,12),dtype=np.float64)
    out = cp.asarray(np.full((n,cols,4,6,2),np.nan))
    for first in range(0,int(data[:,8:].max()/60)+1,1024):
        kernel(((n*cols+31)//32,),(32,),(envs,params,cache,out,
               np.int32(n),np.int32(cols),np.int32(first),np.int32(first+1024)))
    states = out.get()
    from research.s12_model import EPS
    results = []
    for i,(_,r,_,_,_) in enumerate(jobs):
        m = len(r["epochs"])
        jac = np.zeros((m,3,3))
        for j in range(cols):
            z = states[i,j,:m,:,0]+1j*EPS*states[i,j,:m,:,1]
            pos = np.stack([cartesian(torch.from_numpy(s)).numpy()[:3] for s in z])/1000
            if cols==3:
                jac[:,:,j] = pos.imag/EPS
        results.append((pos.real.copy(),jac))
    return results
