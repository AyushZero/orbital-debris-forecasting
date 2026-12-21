"""Retrospective ANDE laser range check, reusing the previous observation times."""
from research.energy_fit import ROOT,read,lock,positions,load,torch,features,np
from research.xyz_laser import coordinates,passes,site,PRIOR,Satrec,observed,transform,DAY
from research.energy_prepare import XYZ


def replay():
    torch.set_num_threads(1)
    sites=coordinates()
    tracks={}
    labels={}
    for k,pairs in read(PRIOR/"ande.json").items():
        sats=[Satrec.twoline2rv(*p) for p in pairs]
        tracks[k]={observed(s)[0]:s for s in sats}
        labels[k]=passes(k,sites)
    data=[]
    geometry=[]
    for row in read(XYZ/"ande-predictions.json"):
        k,origin=row["id"],row["origin"]
        track=tracks[k]
        times=sorted(t for t in track if origin-14*DAY<=t<=origin)
        x=transform([observed(track[t]) for t in times])[:,:7]
        data.extend(features(x,[row["days"]]))
        station,tx,tof=labels[k][row["day"]]
        assert station==row["station"] and abs(origin+row["days"]*DAY-tx-tof/2)<1.e-5
        geometry.append((site(sites[station],tx),site(sites[station],tx+tof),299792.458*tof/2))
    errors=read(XYZ/"ande-errors.json")
    assert len(errors)==len(data)
    for r,p,(a,b,y) in zip(errors,positions(data,load(ROOT/"selected.json")),geometry):
        r["joint"]=abs((np.linalg.norm(a-p)+np.linalg.norm(b-p))/2-y)
    lock(ROOT/"laser.json",errors)
    for h in (7,30):
        for m in ("joint","unified","sgp4"):
            values=[r[m] for r in errors if r["h"]==h]
            print(h,m,len(values),np.median(values))


if __name__=="__main__":
    replay()
