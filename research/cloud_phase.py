"""Matched cloud-loss and companion-input experiment. No future membership filter."""
from concurrent.futures import ProcessPoolExecutor
import json
import numpy as np
import torch
from research.cloud_joint_train import dataset,train,Joint,R,event,BASE,SEEDS,atomic
from research.cloud_joint_score import FOLDS,OUT as PREVIOUS

OUT = BASE.parent/"cloud-phase-v1"
MODES = ("point","cloud","peer","both")


class Companion(Joint):
    def __init__(self):
        super().__init__()
        self.effect = torch.nn.Linear(3,1,bias=False).double()
        torch.nn.init.zeros_(self.effect.weight)

    def condition(self,context):
        # Multiplicative peer adjustment bounded by exp(+/-0.2).
        shift = .2*self.effect(context).flatten().tanh()
        return lambda h,drivers:self.density(h,drivers)+shift


def companions(rows,s,x,limit=50):
    """Aggregate other prefixes by proximity in issue time and perigee.

    Input must be a single panel. The two collision parents share an event.
    Neighbors use neither future label availability nor measured target errors.
    """
    ids = np.array([r["id"] for r in rows])
    if len(set(ids))!=len(ids) or limit<1:
        raise ValueError("One prefix per object required and positive limit")
    issue = np.array([r["issue"] for r in rows])
    latest = np.array([r["times"][-1] for r in rows])
    if (latest>issue).any():
        raise ValueError("Post-issue observation")
    group = np.array([event(r["cloud"]) for r in rows])
    hp = (R*(s[:,6]*(1-s[:,2])-1)).numpy()
    prior,recent = [a.numpy() for a in x[-2:]]
    change = np.clip(np.log((recent+1e-7)/(prior+1e-7)),-2,2)
    out = np.zeros((len(ids),3))
    counts = np.zeros(len(ids),int)
    for i in range(len(ids)):
        age = (issue[i]-latest)/86400
        dh = abs(hp-hp[i])
        k = np.where((group==group[i]) & (issue<=issue[i]) & (age<=3) &
                     (dh<=100) & (ids!=ids[i]))[0]
        if not len(k):
            continue
        order = np.lexsort((ids[k],age[k]+dh[k]/50))
        k = k[order[:limit]]
        counts[i] = len(k)
        v = change[k]
        m = np.median(v)
        out[i] = (m,np.median(abs(v-m)),np.mean(v>0)-.5)
    return torch.from_numpy(out),counts


def worker(fold):
    torch.set_num_threads(1)
    rows,blocks,s,index,x,env = dataset()
    n = len(json.loads((BASE/"original.json").read_text()))
    parts = [companions(rows[b],s[b],tuple(a[b] for a in x))[0] for b in (slice(n),slice(n,None))]
    peers = torch.cat(parts)
    blocks = [b for b in blocks if b[0]!=fold]
    ids = sorted({rows[i]["id"] for _,k,_,_ in blocks for i in k})
    old = json.loads((PREVIOUS/f"{fold}.json").read_text())
    assert ids==old["ids"] and set(ids).isdisjoint(r["id"] for r in rows if event(r["cloud"])==fold)
    replay = train(0,blocks,s,index,x,env)
    if replay!=old["nets"][0]:
        raise ValueError(f"Unmatched training replay: {fold}")
    for mode in ("point","peer","both"):
        use = mode!="point"
        weights = [train(seed,blocks,s,index,x,env,cloud_weight=.2 if mode=="both" else 0.,
                         model=Companion if use else Joint,peers=peers if use else None)
                   for seed in SEEDS]
        atomic(OUT/f"{fold}_{mode}.json",dict(ids=ids,nets=weights))
        print(fold,mode,flush=True)


if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=3) as pool:
        list(pool.map(worker,FOLDS))
