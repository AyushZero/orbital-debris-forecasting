"""Select held-out parents using catalogue membership and timing only."""
from research.orbit_coverage import RAW,Satrec,verify_checksum,sat_epoch_datetime,DAY,utc,ZipFile,csv,json,Path
from research.aligned_data import DEST
from research.full_train import lock,digest

GROUPS={2021:{"2018-084":"H-2A DEB"},2023:{"1992-072":"ARIANE 42P+ DEB","1987-011":"COSMOS 1818 COOLANT"}}


def collect(year,prior):
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        ids={r["NORAD_CAT_ID"]:r["INTLDES"][:8] for r in csv.DictReader(f)
             if r["OBJECT_TYPE"]=="DEBRIS" and GROUPS[year].get(r["INTLDES"][:8])==r["SATNAME"]}
    assert not prior.intersection(ids),prior.intersection(ids)
    if year==2023:
        ids["39634"]="S1A"
    tracks={k.encode():{} for k in ids}
    path=RAW/f"tle{year}.txt.zip"
    start=utc(f"{year}-01-01")
    with ZipFile(path) as z,z.open(f"tle{year}.txt") as f:
        for a in f:
            if a[:2]!=b"1 " or a[2:7] not in tracks or a[18:20]!=str(year)[2:].encode():
                continue
            b=next(f)
            if b[:7]!=b"2 "+a[2:7] or not a[68:69].isdigit() or not b[68:69].isdigit():
                continue
            lines=[s[:69].decode() for s in (a,b)]
            try:
                verify_checksum(*lines)
                epoch=sat_epoch_datetime(Satrec.twoline2rv(*lines)).timestamp()
            except ValueError:
                continue
            tracks[a[2:7]].setdefault(epoch,lines)
    records=[]
    for k,g in ids.items():
        data=tracks[k.encode()]
        if not data:
            continue
        times=sorted(data)
        end=start+24*DAY if g=="S1A" else times[0]+14*DAY
        prefix=[t for t in times if end-14*DAY<=t<=end]
        if len(prefix)<3 or prefix[-1]-prefix[0]<7*DAY:
            continue
        origin=prefix[-1]
        sat=Satrec.twoline2rv(*data[origin])
        if not 120<sat.a*sat.radiusearthkm*(1-sat.ecco)-sat.radiusearthkm<2100:
            continue
        epochs={}
        for h,tol in [(7,.5),(30,1.)]:
            t=min(times,key=lambda t:abs(t-origin-h*DAY)) if g!="S1A" else end+h*DAY
            if abs(t-origin-h*DAY)<=tol*DAY:
                epochs[str(h)]=t
        if epochs:
            records.append(dict(id=k,cloud=g,origin=origin,epochs=epochs,tle=[data[t] for t in prefix],
                         labels={h:data[t] for h,t in epochs.items()} if g!="S1A" else {}))
    for g in sorted(set(ids.values())):
        print(g,sum(v==g for v in ids.values()),[sum(r["cloud"]==g and h in r["epochs"] for r in records) for h in ("7","30")],flush=True)
    lock(DEST/f"holdout-{year}.json",records)


if __name__=="__main__":
    prior=set(json.load(open("results/s22-v1/lock-v2/blocked.json")))|set(json.load(open("data/clean/index.json")))
    for p in Path("results").glob("**/members.csv"):
        with p.open(encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                prior.add(r.get("id") or r.get("NORAD_CAT_ID"))
    for year in GROUPS:
        collect(year,prior)
