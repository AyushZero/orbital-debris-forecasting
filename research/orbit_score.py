"""Score only the sealed forecasts at exact matched catalogue epochs."""
from zipfile import ZipFile
import numpy as np
from sgp4.io import verify_checksum
from research.orbit_coverage import RAW
from research.orbit_transfer import RUN,read,lock,digest,observed,Satrec,transform,FAIL
from research.accuracy_fit import interval
from research.catalogue_reference import save_csv


def targets(rows):
    keys = {(r["id"],r["epoch"]) for r in rows}
    ids = {k.encode() for k,t in keys}
    result = {}
    with ZipFile(RAW/"tle2008.txt.zip") as z,z.open("tle2008.txt") as stream:
        for line in stream:
            if line[:2]!=b"1 " or line[2:7] not in ids or line[18:20]!=b"08":
                continue
            a,b = line[:69].decode(),next(stream)[:69].decode()
            assert b.startswith("2 "+a[2:7])
            verify_checksum(a,b)
            sat = Satrec.twoline2rv(a,b)
            from sgp4.conveniences import sat_epoch_datetime
            key = a[2:7],sat_epoch_datetime(sat).timestamp()
            if key in keys and key not in result:
                result[key] = observed(sat)
    assert set(result)==keys
    return dict(zip(result,transform(list(result.values()))[:,1:4]/1000))


if __name__=="__main__":
    path = RUN/"predictions.json"
    rows = read(path)
    assert len(rows)==617
    lock(RUN/"sealed.json",dict(predictions=digest(path),config=digest(RUN/"freeze.json")))
    q = targets(rows)
    errors = []
    methods = ("sgp4","hybrid","coupled","own")
    for r in rows:
        y = q[r["id"],r["epoch"]]
        e = {k:FAIL if r[k] is None else float(np.linalg.norm(y-r[k])) for k in methods}
        errors.append(dict(id=r["id"],cloud=r["cloud"],h=r["h"],**e))
    lock(RUN/"errors.json",errors)
    for h in (30,7):
        sub = [r for r in errors if r["h"]==h]
        print(h,len(sub))
        for k in methods:
            a = np.array([r[k] for r in sub])
            print(k,"median mean p90 failed",np.round([np.median(a),a.mean(),np.quantile(a,.9),sum(a==FAIL)],3))
            for ref in (["sgp4","coupled"] if k=="own" else ["sgp4"] if k!="sgp4" else []):
                b = np.array([r[ref] for r in sub])
                print("vs",ref,"wins CI max regression",np.round([sum(a<b),*interval(a,b,sub),max(a-b)],3))
