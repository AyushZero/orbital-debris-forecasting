"""Fixed post-score comparisons. No weight updates."""
from research.dynamic_forecast import ROOT,forecast,read,lock,np,torch
from research.transfer_issue import position,ROOT as PREV,augment
from research.transfer_slr import passes,stations,site,Satrec,observed,transform,DAY
from research.solar_features import cached_atm
from research import transfer_fit as tf
from unittest.mock import patch


def previous():
    rows=read(ROOT/"states-2025.json")
    y=transform([observed(Satrec.twoline2rv(*labels[r["id"]][str(r["h"])])) for r in rows])
    with patch.object(tf,"atm",cached_atm):
        scores=[dict(id=r["id"],h=r["h"],old=float(np.linalg.norm(position(augment(r),"solar-model")-t[1:4]/1000)))
                for r,t in zip(rows,y)]
    lock(ROOT/"previous.json",scores)
    for h in (7,30):
        x=np.array([s["old"] for s in scores if s["h"]==h])
        a=np.array([s["primary"] for s in read(ROOT/"errors.json") if s["h"]==h])
        print(h,"old median mean p90 new wins",np.median(x),x.mean(),np.quantile(x,.9),sum(a<x),flush=True)


def slr():
    coords=stations()
    pts=passes()
    sats=[Satrec.twoline2rv(*s) for s in read(PREV/"envisat.json")]
    track={observed(s)[0]:s for s in sats}
    audit=read(PREV/"station-audit.json")
    results=[]
    for r in read(PREV/"solar-slr-predictions.json"):
        k,t,tof=pts[r["i"]]
        assert r["station"]==k and t==r["tx"]
        d=t-r["h"]*DAY
        x=transform([observed(track[s]) for s in sorted(track) if d-14*DAY<=s<=d])[:,:7]
        assert x[-1,0]==r["origin"]
        y=forecast(x,[(t+tof/2-x[-1,0])/DAY])[0]["position_km"]
        a,b=site(coords[k],t),site(coords[k],t+tof)
        def error(p):
            return abs((np.linalg.norm(a-p)+np.linalg.norm(b-p))/2-299792.458*tof/2)
        results.append(dict(i=r["i"],h=r["h"],visible=audit[r["i"]]["elevation"]>=0,
                            new=error(y),sgp4=error(r["sgp4"])))
    lock(ROOT/"laser.json",results)
    for h in (7,30):
        for strict in (False,True):
            a,b=[np.array([r[k] for r in results if r["h"]==h and (not strict or r["visible"])]) for k in ("new","sgp4")]
            print(h,strict,len(a),np.median(a),np.median(b),sum(a<b))


if __name__=="__main__":
    torch.set_num_threads(1)
    labels=read(ROOT/"labels.json")
    previous()
    slr()
