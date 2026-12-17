"""Direct replay from extracted TLE lines and audit of cached receipts."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from math import dist
from sgp4.api import Satrec
from sgp4.conveniences import sat_epoch_datetime
from research.calendar_extract import OUT,YEARS,digest,seal,load,log
from research.confirm_inventory import save
import json

def read(p):
    return json.loads(p.read_text())


def verify(year):
    folder=OUT/str(year)
    src=folder/"pairs.txt"
    assert read(folder/"extracted.json")["hash"]==digest(src)
    for p,h in read(folder/"data-inputs-v2.json").items():
        assert digest(Path(p))==h
    rows=[]
    for g in read(folder/"data.json")["groups"]:
        result=folder/g
        for m,h in read(result/"complete.json")["tables"].items():
            assert digest(result/(m+".csv"))==h
        rows.extend(load(result/"predictions.csv"))
    needed={(r["id"],float(r[t])) for r in rows for t in ("origin","epoch")}
    satellites={}
    with src.open() as f:
        for a in f:
            b=next(f)
            sat=Satrec.twoline2rv(a,b)
            key=str(sat.satnum),sat_epoch_datetime(sat).timestamp()
            if key in needed and key not in satellites:
                satellites[key]=(sat,min(len(a.strip()),len(b.strip()))>=69)
    assert satellites.keys()==needed
    largest=0.
    clean=0
    for r in rows:
        (s,x),(t,y)=[satellites[r["id"],float(r[k])] for k in ("origin","epoch")]
        assert x==(r["checks"]=="ok")
        assert 29*86400<=float(r["epoch"])-float(r["origin"])<=31*86400
        a,p,_=s.sgp4(t.jdsatepoch,t.jdsatepochF)
        b,q,_=t.sgp4(t.jdsatepoch,t.jdsatepochF)
        assert not a and not b
        largest=max(largest,abs(dist(p,q)-float(r["sgp4"])))
        clean+=int(x and y)
    assert largest<1e-7
    result=dict(year=year,n=len(rows),both_checksums=clean,max_difference_km=largest)
    seal(folder/"verified.json",result)
    return result


def main():
    if not __debug__: raise RuntimeError("Enable assertions")
    for name in ("eval-inputs-v2.json","fit-inputs.json"):
        for p,h in read(OUT/name).items():
            assert digest(Path(p))==h
    for name in ("fregat-audit/complete.json","prior-period/complete.json","reported.json"):
        path=OUT/name
        for p,h in read(path).items():
            assert digest(path.parent/p)==h
    summary=[]
    with ProcessPoolExecutor(max_workers=2) as pool:
        for r in pool.map(verify,YEARS):
            summary.append(r)
            log(f"H11 raw replay {r}")
    save(OUT/"verification.csv",summary)


if __name__=="__main__":
    main()
