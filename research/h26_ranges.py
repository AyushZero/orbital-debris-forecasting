"""Paired draws with the same launch and time weights for every method."""
import numpy as np
from research.h26_score import KEYS, estimate
from research.h26 import METHODS


def draws(n, length, rng, reps):
    valid = []
    rejected = 0
    remaining = reps
    while remaining:
        k = 8 // length
        w = np.repeat(rng.multinomial(k, np.ones(k)/k, remaining), length, axis=1)
        good = np.einsum("bt,gst->bgs", w, n).min((1,2)) > 0
        valid.append(w[good])
        rejected += int((~good).sum())
        remaining -= int(good.sum())
    return np.vstack(valid), rejected


def intervals(panels, reps=10000):
    rng = np.random.default_rng(2601)
    n = panels["h24","fixed"][0]
    if any(not np.array_equal(n,p[0]) for p in panels.values()):
        raise ValueError("Unpaired windows")
    g = len(n)
    groups = rng.multinomial(g, np.ones(g)/g, reps)/g
    out = []
    for length in (0,1,2):
        w, rejected = draws(n,length,rng,reps) if length else (np.ones((reps,8)),0)
        w = np.vstack((np.ones(8),w))
        weights = np.vstack((np.ones(g)/g,groups))
        values = {key: np.einsum("bg,bgk->bk",weights,estimate(panel,w))
                  for key,panel in panels.items()}
        for m in METHODS:
            for base in (["clock"] if m=="h24" else ["clock","h24"]):
                ref = (m,"original") if base=="clock" else ("h24","fixed")
                diff = values[m,"fixed"]-values[ref]
                for j,key in enumerate(KEYS):
                    lo,hi = np.quantile(diff[1:,j],[.025,.975])
                    out.append(dict(block_days=40*length, method=m, reference=base, metric=key,
                                    estimate=diff[0,j], lower=lo, upper=hi, draws=reps, rejected=rejected))
    return out
