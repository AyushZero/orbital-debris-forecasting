"""Paired held-out position errors, with separate precise spacecraft reference."""
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from astropy.coordinates import ITRS,GCRS,CartesianRepresentation
from astropy import units as u
from astropy.time import Time
from research.aligned_data import DEST,read
from research.orbit_transfer import observed,transform,Satrec
from research.full_train import FAIL,digest,lock
from research.accuracy_fit import interval
from debris.prepare import utc


def precise(epoch):
    for file in Path("data/raw/sentinel-precise").glob("*.EOF"):
        root=ET.parse(file).getroot()
        assert root.findtext(".//Ref_Frame")=="EARTH_FIXED"
        prev=None
        for node in root.iter("OSV"):
            t=utc(node.findtext("UTC")[4:])
            if prev and prev[0]<=epoch<=t:
                ta,other=prev
                assert t-ta==10 and all(n.findtext("Quality")=="NOMINAL" for n in (node,other))
                def vector(n,prefix):
                    return np.array([float(n.findtext(prefix+c)) for c in "XYZ"])
                f=(epoch-ta)/(t-ta)
                xyz=((1+2*f)*(1-f)**2*vector(other,"")+f*f*(3-2*f)*vector(node,"")+
                     (t-ta)*(f*(1-f)**2*vector(other,"V")-f*f*(1-f)*vector(node,"V")))
                instant=Time(epoch,format="unix",scale="utc")
                return ITRS(CartesianRepresentation(xyz*u.m),obstime=instant).transform_to(
                    GCRS(obstime=instant)).cartesian.xyz.to_value(u.km)
            prev=t,node
    raise ValueError("No precise orbit bracket")


if __name__=="__main__":
    for file,sha in read(DEST/"freeze.json")["files"].items():
        assert digest(Path(file))==sha
    path=DEST/"predictions.json"
    lock(DEST/"seal.json",dict(predictions=digest(path),scorer=digest(Path(__file__))))
    recs={r["id"]:r for y in (2021,2023) for r in read(DEST/f"holdout-{y}.json")}
    results=[]
    for r in read(path):
        if r["cloud"]=="S1A":
            target=precise(r["epoch"])
        else:
            pair=recs[r["id"]]["labels"][str(r["h"])]
            z=observed(Satrec.twoline2rv(*pair))
            assert z[0]==r["epoch"]
            target=transform([z])[0,1:4]/1000
        e={k:FAIL if r[k] is None else float(np.linalg.norm(target-r[k])) for k in ("tail","old","sgp4")}
        results.append(dict(id=r["id"],cloud=r["cloud"],h=r["h"],**e))
    lock(DEST/"heldout-errors.json",results)
    for cloud in sorted({r["cloud"] for r in results}):
        for h in (7,30):
            sub=[r for r in results if r["cloud"]==cloud and r["h"]==h]
            a,o,b=[np.array([r[k] for r in sub]) for k in ("tail","old","sgp4")]
            print(cloud,h,len(sub),np.round([np.median(a),np.median(o),np.median(b),a.mean(),b.mean(),
                  sum(a<b),sum(a==FAIL),sum(b==FAIL),*interval(a,b,sub)],3))
