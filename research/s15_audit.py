"""Pre-2009 source inventory. Never rank by forecast errors."""
from pathlib import Path
import hashlib
import numpy as np
import torch
from research.s12_data import o,DATA,TOL
from debris.prepare import utc

ROOT = Path("results/s15-v1")
OUT = ROOT/"audit-v2"
RAW = [o.data.RAW/f"gp-annual-{year}.csv" for year in (2007,2008)]
CUT = utc("2009-01-01")


def matches(x,i):
    t = (x[:,0]-x[i,0])/o.DAY
    result = {}
    for h in (1,3):
        j = int(np.argmin(abs(t-h)))
        if abs(t[j]-h)<=TOL[h] and x[j,0]<CUT:
            result[str(h)] = j
    return result


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    index = o.data.CLEAN/"index.json"
    prior = Path("results/s10-v1/audit/blocked.json")
    files = [Path(__file__),index,prior,DATA/"split.csv",Path("research/s12_data.py"),
             Path("debris/run.py"),Path("debris/model.py")]
    for year,path in zip((2007,2008),RAW):
        meta = path.with_name(f"annual-{year}.json")
        assert hashlib.sha256(path.read_bytes()).hexdigest()==o.read(meta)["csv_sha256"]
        files.extend([meta,path])
    blocked = set(o.read(prior))
    used = {r["id"] for r in o.load(DATA/"split.csv")}
    tracks = {k:o.data.CLEAN/(k+".npy") for k,c in o.read(index).items() if c=="fengyun"}
    o.receipt(OUT/"inputs.json",files+list(tracks.values()))
    rows = []
    for k,path in tracks.items():
        x = np.load(path)
        x = x[x[:,0]<CUT]
        r = dict(id=k,blocked=int(k in blocked),original=int(k in used),status="no_prefix",
                 origin=None,n=0,peri=None,labels="")
        rows.append(r)
        prefix = o.prefix(x) if len(x) else None
        if prefix is None:
            continue
        i = prefix[0]
        y = o.elements(torch.tensor(x[i,1:7])).numpy()
        targets = matches(x,i)
        r.update(status="eligible" if targets else "missing",origin=x[i,0],n=i+1,
                 peri=(y[0]/(1+np.hypot(*y[1:3]))-o.R)/1000,labels="".join(targets))
    counts = {}
    for name,subset in (("all",rows),("original",[r for r in rows if r["original"]]),
                        ("outside_blocked",[r for r in rows if not r["blocked"]])):
        eligible = [r for r in subset if r["status"]=="eligible"]
        counts[name] = dict(total=len(subset),prefix=sum(r["n"]>0 for r in subset),eligible=len(eligible),
                            **{f"below_{h}":sum(r["peri"]<h for r in eligible) for h in (300,350,400,445)})
    counts = {k:{a:int(b) for a,b in v.items()} for k,v in counts.items()}
    print(counts)
    o.save_csv(OUT/"coverage.csv",rows)
    o.atomic(OUT/"counts.json",counts)
    o.receipt(OUT/"complete.json",[OUT/m for m in ("inputs.json","counts.json","coverage.csv")])
    o.log(f"S15a1 verified 2007/08 hashes. {counts['outside_blocked']}")


if __name__=="__main__":
    main()
