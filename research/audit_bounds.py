"""Exploratory 2009 audit. Run python -m research.audit_bounds with local archives."""
from collections import Counter
from hashlib import sha256
from itertools import combinations

import numpy as np
import torch
from scipy.stats import spearmanr

from research.s20_fit import prefix
from research.s25_diagnostics import ROOT, group, o


def main():
    o.g.verify(ROOT / "complete.json")
    path = ROOT / "individual.csv"
    print("S25 input SHA256", sha256(path.read_bytes()).hexdigest())
    rows = [r for r in o.load(path) if r["panel"] == "full" and r["method"] == "coupled"]
    assert len(rows) == len({r["id"] for r in rows}) == 105
    print(Counter((r["cloud"], group(r)) for r in rows))
    assert {r["cloud"] for r in rows} == {"cosmos2251", "iridium"}
    data = []
    for r in rows:
        if group(r) == "fallback":
            continue
        x = prefix(r)
        assert len(x) == int(r["n"])
        y = o.elements(torch.tensor(x[-1, 1:7])).numpy()
        peri = (y[0] / (1 + np.hypot(y[1], y[2])) - o.R) / 1000
        hits = ("interior", "one", "two", "three").index(group(r))
        data.append((r["cloud"], hits, peri, len(x), float(r["km"])))
    assert len(data) == 101
    for key in ["all", *sorted({d[0] for d in data})]:
        a = np.array([d[1:] for d in data if key == "all" or d[0] == key])
        print(key, "Spearman with km: hits, perigee, n", spearmanr(a).statistic[:-1, -1].round(3))
        for i in range(4):
            b = a[a[:, 0] == i]
            if len(b):
                print(i, len(b), "median peri,n,km", np.median(b[:, 1:], axis=0).round(2))
    for width in [10, 25, 50]:
        pairs = [(a,b) for a,b in combinations(data,2)
                 if a[0] == b[0] and abs(a[2]-b[2]) <= width and a[1] != b[1]]
        print(width, "km same parent, unequal hits, pairs, unique objects", len(pairs),
              len({id(x) for p in pairs for x in p}))
        for j, sign in [(1,1),(2,-1)]:
            print("concordance", j, np.mean([.5+.5*sign*np.sign((a[j]-b[j])*(a[4]-b[4]))
                                              for a,b in pairs]).round(3))


if __name__ == "__main__":
    main()

