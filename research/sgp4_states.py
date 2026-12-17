"""Reconstruct exact reference states and a prefix-median B* comparator."""
from pathlib import Path
import csv
import json
import numpy as np
from astropy.time import Time
from sgp4.api import Satrec, WGS72
from debris.prepare import CLEAN, transform, atomic
from debris.run import prefix, fingerprint
from research.catalogue_reference import OUT, sources, save_csv

ROOT = Path("results/sgp4-hybrid-v1")
HORIZONS = (30,7,90,180)


def clone(s, b):
    copy = Satrec()
    copy.sgp4init(WGS72, "i", s.satnum, (s.jdsatepoch-2433281.5)+s.jdsatepochF,
                  b,s.ndot,s.nddot,s.ecco,s.argpo,s.inclo,s.mo,s.no_kozai,s.nodeo)
    return copy


def features(x,s,weather):
    b = x[:,7]
    day = int(x[-1,0]//86400)
    flux, ap, *kp = weather[str(day-1)]
    return dict(altitude=s.a*s.radiusearthkm-s.radiusearthkm,ecc=s.ecco,
                inclination=s.inclo,flux=flux,ap=ap,kp=kp[-1],
                bstar=b[-1],median_b=np.median(b),mad_b=np.median(abs(b-np.median(b))),
                drift_b=np.median(b[len(b)//2:])-np.median(b[:len(b)//2]),
                count=len(b),span=(x[-1,0]-x[0,0])/86400)


def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    index=json.loads((CLEAN/"index.json").read_text())
    weather=json.loads((CLEAN/"weather.json").read_text())
    paths=[Path(__file__),CLEAN/"index.json",CLEAN/"weather.json",OUT/"origins.json"]
    paths += [OUT/f"events-{h}d.csv" for h in HORIZONS]
    paths += sorted(Path("data/raw").glob("gp-annual-*.csv"))
    paths += [CLEAN/f"{k}.npy" for k in sorted(index)]
    config=dict(inputs=fingerprint(paths))
    stamp=ROOT/"manifest-v2.json"
    if not stamp.exists() and (ROOT/"manifest.json").exists():
        assert fingerprint([ROOT/"sgp4_states.py",*paths[1:]])==json.loads((ROOT/"manifest.json").read_text())["inputs"]
    if stamp.exists() and json.loads(stamp.read_text())!=config:
        raise ValueError("Changed inputs. Use a fresh output directory.")
    atomic(stamp,config)
    todo = [h for h in HORIZONS if not (ROOT/f"states-{h}.csv").exists()]
    if not todo:
        return
    tracks={k:np.load(CLEAN/f"{k}.npy") for k in index}
    origins={k:(x[p[0],0],p[0]) for k,x in tracks.items() if (p:=prefix(x)) is not None}
    sats=sources(origins)
    inputs={k:features(tracks[k][:i+1],sats[k],weather) for k,(_,i) in origins.items()}
    smooth={k:clone(s,inputs[k]["median_b"]) for k,s in sats.items()}
    for h in todo:
        with (OUT/f"events-{h}d.csv").open() as f:
            rows=[r for r in csv.DictReader(f) if r["status"]=="ok"]
        times=Time([float(r["epoch"]) for r in rows],format="unix")
        raw=[]
        for r,jd,frac in zip(rows,times.jd1,times.jd2):
            key=r["id"]
            t=float(r["epoch"])
            x=tracks[key]
            j=np.searchsorted(x[:,0],t)
            assert x[j,0]==t and origins[key][0]==float(r["origin"])<t
            r.update(inputs[key])
            for axis,value in zip("xyz",x[j,1:4]/1000):
                r["truth_"+axis]=value
            code,pos,vel=sats[key].sgp4(jd,frac)
            assert not code
            raw.append((t,*pos,*vel,0))
            err,p,v=smooth[key].sgp4(jd,frac)
            r["smooth_code"]=err
            raw.append((t,*p,*v,0) if not err else raw[-1])
        states=transform(raw)[:,1:7]/1000
        for i,r in enumerate(rows):
            for name,state in zip(("base","smooth"),states[2*i:2*i+2]):
                r.update({name+"_"+a:y for a,y in zip("xyzuvw",state)})
            truth=np.array([r["truth_"+a] for a in "xyz"])
            actual=np.linalg.norm(states[2*i,:3]-truth)
            ref=float(r["error_km"])
            if abs(actual-ref)>=1e-6:
                print("roundoff check",r["id"],actual,ref,abs(actual-ref),flush=True)
            assert np.isclose(actual,ref,rtol=2e-15,atol=1e-6),r["id"]
        save_csv(ROOT/f"states-{h}.csv",rows)
        print(h,len(rows),flush=True)


if __name__=="__main__":
    main()
