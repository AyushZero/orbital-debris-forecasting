"""Completed-day MSIS profile history for a causal relaxation target."""
import json
import numpy as np
import torch
from research.cloud_atmosphere import BASE,profiles
from research.cloud_density import Atmosphere
from research.cloud_joint_exits import OUT


def trailing(days,log,drv,origins):
    # Include the issue-date profile: its drivers end the previous UTC day.
    wanted = origins[:,None]-np.arange(27)
    k = np.searchsorted(days,wanted)
    if not np.array_equal(days[k],wanted):
        raise ValueError("Incomplete atmospheric history")
    return np.log(np.exp(log[k]).mean(1)),drv[k].mean(1)


def run():
    OUT.mkdir(exist_ok=True)
    env = Atmosphere()
    origins = np.unique([int(r["times"][-1]//86400) for p in ("original","sync")
                         for r in json.loads((BASE/f"{p}.json").read_text())])
    missing = np.setdiff1d(origins[:,None]-np.arange(27),env.days)
    log,drv = profiles(missing)
    days = np.r_[env.days,missing]
    order = np.argsort(days)
    mean,drivers = trailing(days[order],np.vstack((env.log.numpy(),log))[order],
                            np.vstack((env.drv.numpy(),drv))[order],origins)
    np.savez(OUT/"trailing.npz",days=origins,log=mean,drv=drivers)


class Climate:
    def __init__(self,env):
        self.cos = env.cos
        self.days = env.days
        self.log = torch.full_like(env.log,float("nan"))
        self.drv = torch.full_like(env.drv,float("nan"))
        with np.load(OUT/"trailing.npz") as f:
            k = np.searchsorted(env.days,f["days"])
            assert np.array_equal(env.days[k],f["days"])
            self.log[k] = torch.from_numpy(f["log"])
            self.drv[k] = torch.from_numpy(f["drv"])


if __name__=="__main__":
    run()
