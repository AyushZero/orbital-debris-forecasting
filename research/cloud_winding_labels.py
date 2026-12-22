"""Post-issue labels only. Never used in features, controls or integration at inference."""
import csv
import json
import numpy as np
import torch
from research.cloud_phase_cycles import unwrap,TAU,initial,coefficients
from research.cloud_panel import RAW,DAY,utc,save_csv,OUT as BASE

OUT = BASE.parent/"cloud-winding-v2"


def nodes(times,issue,end):
    # Choose one actual observation in each half of the interior. Do not
    # interpolate through missing TLEs or use the same observation twice.
    ratio = (times-issue)/(end-issue)
    chosen = []
    for center in (.3,.7):
        j = int(np.argmin(abs(ratio-center)))
        if abs(ratio[j]-center)<=.18:
            chosen.append(j)
    return chosen


def consistent_arc(row):
    launch = row["history"][-1][0][9:14]
    return all(p[0][9:14]==launch for _,p in row["targets"].values())


def build():
    torch.set_num_threads(1)
    OUT.mkdir(exist_ok=True)
    rows = []
    bounds = {}
    for panel in ("original","sync"):
        for r in json.loads((BASE/f"{panel}.json").read_text()):
            rows.append((panel,r))
            if r["targets"]:
                lo,hi = bounds.get(r["id"],(np.inf,-np.inf))
                bounds[r["id"]] = (min(lo,r["times"][-1]),max(hi,max(t[0] for t in r["targets"].values())))
    arcs = {k:{} for k in bounds}
    for path in sorted(RAW.glob("gp-annual-*.csv")):
        with path.open(encoding="utf-8-sig") as stream:
            for rec in csv.DictReader(stream):
                k = rec["NORAD_CAT_ID"]
                if k not in arcs or rec["OBJECT_TYPE"]!="DEBRIS":
                    continue
                t = utc(rec["EPOCH"])
                if bounds[k][0]<t<bounds[k][1] and float(rec["TLE_LINE2"][52:63])>6.5:
                    arcs[k].setdefault(t,[rec["TLE_LINE1"],rec["TLE_LINE2"]])
    output,flags = [],[]
    for block in range(0,len(rows),64):
        index,pairs = [],[]
        for panel,r in rows[block:block+64]:
            if not r["targets"]:
                continue
            t0,p0 = r["times"][-1],r["history"][-1]
            last = max(t[0] for t in r["targets"].values())
            arc = {t:p for t,p in arcs[r["id"]].items() if t0<t<last and p[0][9:14]==p0[0][9:14]}
            arc[t0] = p0
            for t,p in r["targets"].values():
                arc[t] = p
            ts = np.array(sorted(arc))
            index.append((panel,r,len(pairs),ts))
            pairs.extend(arc[t] for t in ts)
        if not pairs:
            continue
        s = initial(pairs)
        md,wd,*_ = coefficients(s)
        rates = (md+wd).numpy()*1440/TAU
        angle = (s[:,3]+s[:,4]).numpy()
        for panel,r,start,ts in index:
            sl = slice(start,start+len(ts))
            unwrapped,valid = unwrap(ts,angle[sl],rates[sl])
            consistent = consistent_arc(r)
            if not consistent:
                flags.append(dict(panel=panel,id=r["id"],reason="launch mismatch"))
            for h,(end,pair) in r["targets"].items():
                last = int(np.searchsorted(ts,end))
                picks = nodes(ts[:last+1],r["issue"],end) if int(h)>=7 else []
                for m in [*picks,last]:
                    assert ts[m]>r["issue"]
                    output.append(dict(panel=panel,id=r["id"],h=int(h),end=int(m==last),
                        days=(ts[m]-ts[0])/DAY,epoch=ts[m],motion=float(s[start+m,5]),
                        phase=unwrapped[m] if valid[m] and consistent else "",angle=angle[start+m],
                        consistent=int(consistent)))
    save_csv(OUT/"labels.csv",output)
    if flags:
        save_csv(OUT/"conflicts.csv",flags)
    print(len(output),"labels",sum(not r["end"] for r in output),"interior",
          sum(r["phase"]=="" for r in output),"unresolved")


if __name__=="__main__":
    build()
