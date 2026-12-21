"""Separate monthly Sentinel-1A check. Forecast before reading the precise positions."""
from pathlib import Path
from zipfile import ZipFile
from sgp4.io import verify_checksum
from research.aligned_forecast import forecast,DEST,DAY,torch,np,read
from research.orbit_transfer import Satrec,observed,transform,reference
from research.full_train import lock,digest,FAIL
from research.orbit_coverage import RAW
from research.score_fresh import precise,utc


if __name__=="__main__":
    torch.set_num_threads(1)
    assert digest(DEST/"tail.json")==read(DEST/"selected.json")["sha"]
    path=RAW/"tle2023.txt.zip"
    states={}
    with ZipFile(path) as z,z.open("tle2023.txt") as f:
        for a in f:
            if a[:7]!=b"1 39634" or a[18:20]!=b"23":
                continue
            b=next(f)
            if b[:7]!=b"2 39634" or not a[68:69].isdigit() or not b[68:69].isdigit():
                continue
            lines=[s[:69].decode() for s in (a,b)]
            verify_checksum(*lines)
            s=Satrec.twoline2rv(*lines)
            states.setdefault(observed(s)[0],s)
    print("observations",len(states),flush=True)
    predictions=[]
    for month in range(3,12):
        t=utc(f"2023-{month:02d}-15")
        for h in (7,30):
            cutoff=t-h*DAY
            times=sorted(k for k in states if cutoff-14*DAY<=k<=cutoff)
            if len(times)<3 or times[-1]-times[0]<7*DAY or cutoff-times[-1]>(.5 if h==7 else 1)*DAY:
                print("unmatched",month,h)
                continue
            x=transform([observed(states[k]) for k in times])[:,:7]
            row=forecast(x,[(t-times[-1])/DAY],True)[0]
            z,code=reference(states[times[-1]],t)
            predictions.append(dict(month=month,h=h,t=t,origin=times[-1],
                                    sgp4=None if code else z[:3].tolist(),**row))
    lock(DEST/"monthly-predictions.json",predictions)
    files=sorted(Path("data/raw/sentinel-precise").glob("*.EOF"))
    lock(DEST/"monthly-inputs.json",{str(p):digest(p) for p in files+[path,DEST/"monthly-predictions.json"]})
    labels={t:precise(t) for t in sorted({r["t"] for r in predictions})}
    errors=[dict(month=r["month"],h=r["h"],**{k:FAIL if r[k] is None else float(np.linalg.norm(labels[r["t"]]-r[k]))
              for k in ("tail","old","sgp4")}) for r in predictions]
    lock(DEST/"monthly-errors.json",errors)
    for h in (7,30):
        a,o,b=[np.array([r[k] for r in errors if r["h"]==h]) for k in ("tail","old","sgp4")]
        print(h,len(a),np.round([np.median(a),np.median(o),np.median(b),a.mean(),b.mean(),sum(a<b)],3))
