"""Fixed LEO parent inventory, no outcome selection."""
from research.aligned_holdout import RAW,Satrec,verify_checksum,sat_epoch_datetime,DAY,ZipFile,csv,json,Path,lock
from collections import defaultdict
ROOT=Path("results/transfer-v3")
PARENTS={"1983-044","1981-043","1980-073","1985-094","1997-012","2009-055",
         "2020-046","2019-039","1993-014","2008-041","2015-024","2006-050",
         "1970-091","1971-120","2007-005","2013-055","2007-029","2018-081","1997-084"}
if __name__=="__main__":
    ROOT.mkdir(exist_ok=True)
    prior=set(json.load(open("results/s22-v1/lock-v2/blocked.json")))|set(json.load(open("data/clean/index.json")))
    for p in Path("results").glob("**/members.csv"):
        with p.open(encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                prior.add(r.get("id") or r.get("NORAD_CAT_ID"))
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        ids={r["NORAD_CAT_ID"]:r["INTLDES"][:8] for r in csv.DictReader(f)
             if r["OBJECT_TYPE"]=="DEBRIS" and r["INTLDES"][:8] in PARENTS}
    blocked={ids[k] for k in prior if k in ids}
    print("prior parents excluded",blocked,flush=True)
    tracks={k.encode():{} for k,g in ids.items() if g not in blocked}
    with ZipFile(RAW/"tle2023.txt.zip") as z,z.open("tle2023.txt") as stream:
        for a in stream:
            if a[:2]!=b"1 " or a[2:7] not in tracks or a[18:20]!=b"23":
                continue
            b=next(stream)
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
    labels={}
    for key,data in tracks.items():
        k=key.decode()
        times=sorted(data)
        if not times:
            continue
        # First history spanning 7 to 14 days with at least 3 observations.
        for t in times:
            prefix=[s for s in times if t-14*DAY<=s<=t]
            if len(prefix)>=3 and t-prefix[0]>=12*DAY:
                break
        else:
            continue
        origin=prefix[-1]
        sat=Satrec.twoline2rv(*data[origin])
        per,apo=[sat.radiusearthkm*(sat.a*(1+sign*sat.ecco)-1) for sign in (-1,1)]
        if per<=120 or apo>2100:
            continue
        epochs={}
        for h,tol in [(7,.5),(30,1.)]:
            t=min(times,key=lambda t:abs(t-origin-h*DAY))
            if abs(t-origin-h*DAY)<=tol*DAY:
                epochs[str(h)]=t
        if epochs:
            records.append(dict(id=k,cloud=ids[k],origin=origin,epochs=epochs,tle=[data[t] for t in prefix]))
            labels[k]={h:data[t] for h,t in epochs.items()}
    for g in sorted(PARENTS):
        print(g,[sum(r["cloud"]==g and h in r["epochs"] for r in records) for h in ("7","30")])
    lock(ROOT/"inputs.json",records)
    lock(ROOT/"labels.json",labels)
