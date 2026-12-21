"""Audit observation geometry using nearest catalogue epochs, never used in forecasts."""
from research.transfer_slr import stations,passes,site,ROOT,read,lock,observed,Satrec,reference,np
from research.transfer_fit import digest
from pathlib import Path

if __name__=="__main__":
    points=passes()
    coords=stations()
    sats=[Satrec.twoline2rv(*s) for s in read(ROOT/"envisat.json")]
    epochs=np.array([observed(s)[0] for s in sats])
    audit=[]
    for i,(k,tx,tof) in enumerate(points):
        epoch=tx+tof/2
        j=np.argmin(abs(epochs-epoch))
        y,code=reference(sats[j],epoch)
        assert not code
        g=site(coords[k],epoch)
        los=y[:3]-g
        elev=np.degrees(np.arcsin((g@los)/np.linalg.norm(g)/np.linalg.norm(los)))
        audit.append(dict(i=i,station=k,nearest_hours=abs(epoch-epochs[j])/3600,elevation=elev,
                          residual=np.linalg.norm(los)-tof*299792.458/2))
    lock(ROOT/"station-audit.json",audit)
    print("below horizon",[(r["i"],round(r["elevation"]),round(r["residual"])) for r in audit if r["elevation"]<0])
    for h in (7,30):
        sub=[r for r in read(ROOT/"slr-errors.json") if r["h"]==h and audit[r["i"]]["elevation"]>=0]
        print(h,len(sub),[np.median([r[k] for r in sub]) for k in ("new","sgp4")])
    lock(ROOT/"edc-files.json",{p.name:digest(p) for p in Path("data/raw/edc").iterdir()})
