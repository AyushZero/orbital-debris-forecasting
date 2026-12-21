from research.dynamic_forecast import ROOT,read,np,load_model,positions
from research.orbit_transfer import observed,transform,Satrec
from research.cartesian_inventory import ROOT as OUT,lock

def rtn(y,p):
    r,v=y[:3],y[3:]
    er=r/np.linalg.norm(r)
    n=np.cross(r,v)
    en=n/np.linalg.norm(n)
    return (np.stack((er,np.cross(en,er),en))@(np.array(p)-r)).tolist()

if __name__=="__main__":
    labels=read(ROOT/"labels.json")
    rows=read(ROOT/"predictions.json")
    y=transform([observed(Satrec.twoline2rv(*labels[r["id"]][str(r["h"])])) for r in rows])[:,1:7]/1000
    records=[]
    for r,g,z in zip(rows,read(ROOT/"external.json"),y):
        assert r["id"]==g["id"]
        alt=(g["y"][0]/(1+np.hypot(*g["y"][1:3]))-6378137)/1000
        records.append(dict(id=r["id"],h=r["h"],cloud=r["cloud"],alt=alt,n=len(g["t"]),inv=g["inv"],
                        own=rtn(z,r["primary"]),sgp4=rtn(z,r["sgp4"])))
    lock(OUT/"diagnostic.json",records)
    for h in (7,30):
        for high in (True,False):
            rows=[r for r in records if r["h"]==h and (r["alt"]>700)==high]
            for k in ("own","sgp4"):
                a=np.array([r[k] for r in rows])
                print(h,high,k,len(a),np.median(abs(a),0).round(3),np.median(a,0).round(3))
        for r in sorted([r for r in records if r["h"]==h],key=lambda r:-np.linalg.norm(r["own"]))[:5]:
            print(r["id"],r["cloud"],round(r["alt"]),r["n"],round(r["inv"],3),round(np.linalg.norm(r["own"])),round(np.linalg.norm(r["sgp4"])))
