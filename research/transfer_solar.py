"""Later, higher solar activity arcs, restricted to original development objects."""
from research.transfer_inventory import ROOT,RAW,Satrec,verify_checksum,sat_epoch_datetime,DAY,ZipFile,lock
from research.transfer_geometry import one
from research.orbit_transfer import transform,observed
from research.arc_motion import read,ROOT as FULL,atomic
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime,timezone
import numpy as np
from collections import Counter


def job(r):
    result=[]
    try:
        rows=one(r)
    except ValueError as exc:
        if "Outside solver domain" in str(exc):
            return []
        raise
    for row in rows:
        h=str(row["h"])
        target=observed(Satrec.twoline2rv(*r["labels"][h]))
        row.update(split=r["split"],truth=(transform([target])[0,1:4]/1000).tolist())
        result.append(row)
    return result


def select():
    members={r["id"]:r for r in read(FULL/"split.json") if r["split"] in ("train","validation")}
    tracks={k.encode():{} for k in members}
    with ZipFile(RAW/"tle2022.txt.zip") as z,z.open("tle2022.txt") as stream:
        for a in stream:
            if a[:2]!=b"1 " or a[2:7] not in tracks or a[18:20]!=b"22":
                continue
            b=next(stream)
            if b[:7]!=b"2 "+a[2:7] or not a[68:69].isdigit() or not b[68:69].isdigit():
                continue
            lines=[s[:69].decode() for s in (a,b)]
            try:
                verify_checksum(*lines)
                t=sat_epoch_datetime(Satrec.twoline2rv(*lines)).timestamp()
            except ValueError:
                continue
            tracks[a[2:7]].setdefault(t,lines)
    rows=[]
    for key,data in tracks.items():
        k=key.decode()
        m=members[k]
        times=sorted(data)
        # Spread training over the year. Hold validation in November.
        month=(int(k)%9+2 if m["split"]=="train" else 11)
        end=datetime(2022,month,16,tzinfo=timezone.utc).timestamp()
        prefix=[t for t in times if end-14*DAY<=t<=end]
        if len(prefix)<3 or prefix[-1]-prefix[0]<7*DAY:
            continue
        origin=prefix[-1]
        epochs={}
        for h,tol in [(7,.5),(30,1.)]:
            t=min(times,key=lambda t:abs(t-origin-h*DAY))
            if abs(t-origin-h*DAY)<=tol*DAY:
                epochs[str(h)]=t
        if epochs:
            rows.append(dict(id=k,split=m["split"],cloud=m["cloud"],origin=origin,epochs=epochs,
                tle=[data[t] for t in prefix],labels={h:data[t] for h,t in epochs.items()}))
    return rows


if __name__=="__main__":
    path=ROOT/"solar-inputs.json"
    if not path.exists():
        atomic(path,select())
    rows=read(path)
    print(Counter(r["split"] for r in rows),flush=True)
    assert set(r["id"] for r in rows).isdisjoint(r["id"] for r in read(ROOT/"inputs.json"))
    with ProcessPoolExecutor(5) as pool:
        output=[]
        for i,batch in enumerate(pool.map(job,rows,chunksize=5),1):
            output.extend(batch)
            if i%250==0:
                print(i,len(output),flush=True)
    lock(ROOT/"solar.json",output)
    print(len(output))
