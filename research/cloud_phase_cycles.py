"""Retrospective revolution counting on original prefixes only. No training use."""
import csv
import json
import numpy as np
import torch
from research.cloud_phase import BASE,OUT
from research.cloud_panel import RAW,DAY,utc,save_csv
from research.native_elements import initial,coefficients

TAU = 2*np.pi


def unwrap(times,angle,rate,max_gap=7,max_residual=.2):
    """Infer whole turns from neighboring angular rates in revolutions/day.

    Reject ambiguous intervals rather than assuming an endpoint gives the
    revolution count. The gap and residual thresholds are diagnostic choices.
    """
    dt = np.diff(times)/DAY
    advance = np.diff(angle)/TAU
    left,right = rate[:-1]*dt,rate[1:]*dt
    turns = np.rint((left+right)/2-advance)
    mismatch = abs(advance+turns-(left+right)/2)
    valid = ((dt>0)&(dt<=max_gap)&(mismatch<max_residual)&
             (np.rint(left-advance)==turns)&(np.rint(right-advance)==turns))
    return angle+TAU*np.r_[0,np.cumsum(turns)],np.logical_and.accumulate(np.r_[True,valid])


def run():
    torch.set_num_threads(1)
    records = json.loads((BASE/"original.json").read_text())
    targets = {r["id"]:{int(h):v for h,v in r["targets"].items() if int(h)>=30} for r in records}
    selected = {r["id"]:r for r in records if targets[r["id"]]}
    arcs = {k:{r["times"][-1]:r["history"][-1]} for k,r in selected.items()}
    end = {k:max(v[0] for v in targets[k].values()) for k in arcs}
    for path in sorted(RAW.glob("gp-annual-*.csv")):
        with path.open(encoding="utf-8-sig") as stream:
            for rec in csv.DictReader(stream):
                k = rec["NORAD_CAT_ID"]
                if k not in arcs or rec["OBJECT_TYPE"]!="DEBRIS":
                    continue
                t = utc(rec["EPOCH"])
                if not selected[k]["times"][-1]<t<end[k]:
                    continue
                l,b = rec["TLE_LINE1"],rec["TLE_LINE2"]
                if l[9:14]==selected[k]["history"][-1][0][9:14] and float(b[52:63])>6.5:
                    arcs[k].setdefault(t,[l,b])
    results = []
    keys = list(arcs)
    for start in range(0,len(keys),128):
        chunk = keys[start:start+128]
        times,pairs = {},[]
        for k in chunk:
            for t,pair in targets[k].values():
                arcs[k][t] = pair
            times[k] = np.array(sorted(arcs[k]))
            pairs.extend(arcs[k][t] for t in times[k])
        s = initial(pairs)
        md,wd,*_ = coefficients(s)
        rate = (md+wd).numpy()*1440/TAU
        angle = (s[:,3]+s[:,4]).numpy()
        i = 0
        for k in chunk:
            j = i+len(times[k])
            phase,valid = unwrap(times[k],angle[i:j],rate[i:j])
            _,strict = unwrap(times[k],angle[i:j],rate[i:j],3,.05)
            for h,(t,_) in targets[k].items():
                m = int(np.searchsorted(times[k],t))
                results.append(dict(id=k,cloud=selected[k]["cloud"],h=h,intervals=m,
                    valid=int(valid[m]),strict=int(strict[m]),phase=phase[m] if valid[m] else ""))
            i = j
    save_csv(OUT/"cycles.csv",results)
    print("resolved",sum(r["valid"] for r in results),len(results))


if __name__=="__main__":
    run()
