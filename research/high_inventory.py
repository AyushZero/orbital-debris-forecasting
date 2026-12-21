"""Separate launch-level confirmation for >700 km perigee after the initial comparison."""
from research.cartesian_inventory import (ROOT,read,lock,RAW,ZipFile,verify_checksum,Satrec,sat_epoch_datetime,DAY,rank)
from research.cartesian_prepare import build
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime,timezone


if __name__=="__main__":
    used={r["cloud"] for year in (2021,2023,2025) for r in read(ROOT/f"inputs-{year}.json")}
    ids={k.encode():g for k,(g,split) in read(ROOT/"members.json").items() if split=="external" and g not in used}
    data={k:{} for k in ids}
    day={k:datetime(2025,1+rank(k.decode())%10,16,tzinfo=timezone.utc).timetuple().tm_yday for k in ids}
    with ZipFile(RAW/"tle2025.txt.zip") as z,z.open(z.namelist()[0]) as stream:
        for a in stream:
            if a[:2]!=b"1 " or a[2:7] not in data or a[18:20]!=b"25":
                continue
            key=a[2:7]
            b=next(stream)
            if not -15<=float(a[20:32])-day[key]<=32:
                continue
            if b[:7]!=b"2 "+key or not (a[68:69].isdigit() and b[68:69].isdigit()):
                continue
            lines=[s[:69].decode() for s in (a,b)]
            try:
                verify_checksum(*lines)
                t=sat_epoch_datetime(Satrec.twoline2rv(*lines)).timestamp()
            except ValueError:
                continue
            data[key].setdefault(t,lines)
    rows=[]
    labels={}
    for k,track in data.items():
        stop=datetime(2025,1,1,tzinfo=timezone.utc).timestamp()+(day[k]-1)*DAY
        ts=sorted(t for t in track if stop-14*DAY<=t<=stop)
        if len(ts)<3 or ts[-1]-ts[0]<7*DAY:
            continue
        s=Satrec.twoline2rv(*track[ts[-1]])
        per,apo=[s.radiusearthkm*(s.a*(1+j*s.ecco)-1) for j in (-1,1)]
        if per<=700 or apo>2100:
            continue
        epochs={}
        for h,tol in [(7,.5),(30,1)]:
            t=min(track,key=lambda t:abs(t-ts[-1]-h*DAY))
            if abs(t-ts[-1]-h*DAY)<=tol*DAY:
                epochs[str(h)]=t
        if epochs:
            rows.append(dict(id=k.decode(),cloud=ids[k],split="external",per=per,origin=ts[-1],
                             year=2025,tle=[track[t] for t in ts],epochs=epochs))
            labels[k.decode()]={h:track[t] for h,t in epochs.items()}
    lock(ROOT/"high-inputs.json",rows)
    lock(ROOT/"high-labels.json",labels)
    print(len(rows),len(set(r["cloud"] for r in rows)),flush=True)
    with ProcessPoolExecutor(4) as pool:
        histories=[r for group in pool.map(build,rows) for r in group]
    lock(ROOT/"high-geometry.json",histories)
    print(len(histories))
