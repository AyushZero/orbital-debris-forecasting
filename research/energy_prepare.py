"""Shared train and prediction geometry. No future weather or SGP4 inputs."""
from collections import defaultdict,Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from datetime import date
from research.energy_inventory import ROOT,XYZ,PRIOR,OLD,read,lock,Path
from research.high_energy import attach,CLEAN,DAY,np,torch,Satrec,observed,transform
from research.dynamic_forecast import geometry,encode
from research.cartesian_prepare import reference
from research.dynamic_history import profile
from research.full_train import digest

GFZ=Path("data/raw/gfz-energy-v2.txt")
YEARS=(2019,2018,2010,2009,2008,2007)


@lru_cache(None)
def gfz():
    data={}
    for line in GFZ.read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        fields=line.split()
        day=(date(*map(int,fields[:3]))-date(1970,1,1)).days
        data[day]=[float(fields[25]),*map(float,fields[15:23])]
    # Forward-fill missing measurements only from earlier days.
    for day in sorted(data):
        if day-1 in data:
            data[day]=[x if x>=0 else old for x,old in zip(data[day],data[day-1])]
    return data


def drivers(day):
    a=np.array([gfz()[day-i] for i in range(1,29)])
    if np.min(a)<0:
        raise ValueError("Missing weather observations")
    flux,ap=a[:,0],a[:,1:]
    return np.arcsinh([(flux[0]-flux[26])/20,(flux[:3].mean()-flux[25:].mean())/20,
                       flux.std()/20,ap[0,-2:].mean()/15,ap[:3].max()/30,ap.std()/15]).tolist()


def features(x,days):
    rows=geometry(x,days)
    common=attach(encode(rows[0]),x)
    f=common["x"]+drivers(int(common["origin"]//DAY))
    return [dict(x=f,base=common["base"],days=r["days"],p=r["p"],u=r["u"]) for r in rows]


def history(rec):
    return transform([observed(Satrec.twoline2rv(*p)) for p in rec["tle"]])[:,:7]


def prepare(job):
    rec,rows=job
    if "tle" in rec:
        x=history(rec)
    else:
        a=np.load(CLEAN/(rec["id"]+".npy"))[:,:7]
        j=np.searchsorted(a[:,0],rec["origin"])+1
        x=a[j-len(rec["t"]):j]
    assert x[-1,0]==rec["origin"]
    if rows is None:
        rows=[]
        for h,t in rec["epochs"].items():
            y=observed(Satrec.twoline2rv(*rec["labels"][h]))
            assert t==y[0]
            ref,code=reference(Satrec.twoline2rv(*rec["tle"][-1]),t)
            rows.append(dict(h=int(h),days=(t-rec["origin"])/DAY,truth=(transform([y])[0,1:4]/1000).tolist(),
                             sgp4=None if code else ref[:3].tolist()))
    data=features(x,[r["days"] for r in rows])
    for row,r in zip(data,rows):
        row.update(id=rec["id"],cloud=rec["cloud"],origin=rec["origin"],split=rec["split"],
                   h=r["h"],truth=r["truth"],sgp4=r.get("sgp4"))
    return data


def inventory(folder,years,split):
    for y in years:
        labels=read(folder/f"labels-{y}.json") if split!="external" else {}
        for rec in read(folder/f"inputs-{y}.json"):
            if rec["split"]==split:
                if labels:
                    rec["labels"]=labels[rec["id"]]
                yield rec


def jobs(name):
    if name in ("train","validation"):
        return [(r,None) for r in inventory(ROOT,YEARS,name)]
    if name=="legacy":
        return [(r,None) for path,years in [(PRIOR,(2021,2023)),(XYZ,(2022,2024))]
                for r in inventory(path,years,"train")]
    records=defaultdict(list)
    for r in read(OLD/(name+".json")):
        records[r["id"],r["origin"]].append(r)
    if name=="original":
        return [(v[0],v) for v in records.values()]
    path=OLD/"inputs-2024.json" if name=="modern" else OLD.parent/"transfer-v3/solar-inputs.json"
    return [(r,records[r["id"],r["origin"]]) for r in read(path)]


if __name__=="__main__":
    torch.set_num_threads(1)
    lock(ROOT/"features-v2.json",{str(f):digest(f) for f in (GFZ,Path(__file__),Path("research/dynamic_gravity.py"),Path("research/high_energy.py"))})
    with ProcessPoolExecutor(4) as pool:
        for name in ("validation","train","legacy","modern","later","original"):
            path=ROOT/(name+".json")
            if path.exists():
                continue
            tasks=sorted(jobs(name),key=lambda j:j[0]["origin"])
            for block in sorted({(int(r["origin"]//DAY)-i)//15 for r,_ in tasks for i in range(1,16)}):
                profile(block*15)
            print(name,len(tasks),flush=True)
            rows=[r for group in pool.map(prepare,tasks,chunksize=8) for r in group]
            lock(path,rows)
            print(name,Counter((r["split"],r["p"] is None) for r in rows),flush=True)
