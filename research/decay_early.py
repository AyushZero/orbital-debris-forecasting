"""Exploratory 1/3 day checks with the locked model, without requiring week-long survival."""
from research.xyz_inventory import ZipFile,RAW,verify_checksum,Satrec,sat_epoch_datetime,DAY
from research.decay_events import ROOT,EVENTS,read,lock,prepare,ProcessPoolExecutor,predict,observed,transform,error,save_csv
from research.decay_fit import torch,digest
import csv
from bisect import bisect_left


def collect(year):
    event,name=EVENTS[year]
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        tracks={r["NORAD_CAT_ID"].encode():{} for r in csv.DictReader(f)
                if r["INTLDES"][:8]==event and r["SATNAME"]==name and r["OBJECT_TYPE"]=="DEBRIS"}
    with ZipFile(RAW/f"tle{year}.txt.zip") as z,z.open(z.namelist()[0]) as f:
        for a in f:
            if a[:2]!=b"1 " or a[2:7] not in tracks or a[18:20]!=str(year)[2:].encode():
                continue
            b=next(f)
            if b[:7]!=b"2 "+a[2:7] or not (a[68:69].isdigit() and b[68:69].isdigit()):
                continue
            pair=[t[:69].decode() for t in (a,b)]
            try:
                verify_checksum(*pair)
                sat=Satrec.twoline2rv(*pair)
                t=sat_epoch_datetime(sat).timestamp()
            except ValueError:
                continue
            tracks[a[2:7]].setdefault(t,pair)
    inputs=[]
    labels={}
    for key,track in tracks.items():
        times=sorted(track)
        for i,t in enumerate(times):
            left=bisect_left(times,t-14*DAY)
            if i-left<2 or t-times[left]<7*DAY:
                continue
            sat=Satrec.twoline2rv(*track[t])
            per=sat.radiusearthkm*(sat.a*(1-sat.ecco)-1)
            if not 150<=per<445 or sat.radiusearthkm*(sat.a*(1+sat.ecco)-1)>2090:
                continue
            k=key.decode()
            epochs={}
            labels[k]={}
            for h,tol in ((1,.25),(3,.5)):
                match=min(times,key=lambda j:abs(j-t-h*DAY))
                if abs(match-t-h*DAY)<=tol*DAY:
                    epochs[str(h)]=match
                    labels[k][str(h)]=track[match]
            if epochs:
                inputs.append(dict(year=year,cloud=event,id=k,tle=[track[u] for u in times[left:i+1]],origin=t,epochs=epochs))
            break
    print(year,len(inputs),flush=True)
    lock(ROOT/f"early-inputs-{year}.json",inputs)
    lock(ROOT/f"early-labels-{year}.json",labels)


if __name__=="__main__":
    torch.set_num_threads(1)
    for name,sha in read(ROOT/"freeze.json")["files"].items():
        assert digest(type(ROOT)(name))==sha
    records=[]
    for year in EVENTS:
        if not (ROOT/f"early-labels-{year}.json").exists():
            collect(year)
        records.extend(read(ROOT/f"early-inputs-{year}.json"))
    with ProcessPoolExecutor(4) as pool:
        rows=[r for group in pool.map(prepare,records,chunksize=3) for r in group]
    preds=[dict(id=r["id"],year=r["year"],epoch=r["epoch"],h=r["h"],selected=p,control=q,sgp4=r["sgp4"])
           for r,p,q in zip(rows,predict(rows,read(ROOT/"choice.json")["arm"]),predict(rows,"control"))]
    lock(ROOT/"early-issued.json",preds)
    labels={y:read(ROOT/f"early-labels-{y}.json") for y in EVENTS}
    target=transform([observed(Satrec.twoline2rv(*labels[r["year"]][r["id"]][str(r["h"])])) for r in preds])
    scores=[]
    for r,t in zip(preds,target):
        assert r["epoch"]==t[0]
        scores.append(dict(r,**{m:error(r[m],t[1:4]/1000) for m in ("selected","control","sgp4")}))
    lock(ROOT/"early-errors.json",scores)
    save_csv(ROOT/"early-errors.csv",scores)
