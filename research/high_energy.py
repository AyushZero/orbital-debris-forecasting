"""Compare inferred phase curvature against independent orbital-energy change in histories."""
from research.cartesian_fit import ROOT,OLD,read,lock,np,torch,enrich,encode
from research.dynamic_history import R,MU,DAY
from research.orbit_transfer import transform,observed,Satrec
from research.arc_motion import CLEAN
from research.dynamic_gravity import erfa,Time


def extra(r,x):
    assert abs(x[-1,0]-r["origin"])<1.e-4
    t=(x[:,0]-x[-1,0])/DAY
    epoch=Time(r["origin"],format="unix").tt
    rot=erfa.c2i06a(epoch.jd1,epoch.jd2)
    radius=np.linalg.norm(x[:,1:4],axis=1)
    z=(x[:,1:4]@rot[2])/radius
    # Osculating specific orbital energy, including static oblateness.
    E=.5*(x[:,4:7]**2).sum(1)-MU/radius*(1-1.08262668e-3*(R/radius)**2*(3*z*z-1)/2)
    axis=-MU/(2*E)
    drift=-1.5*(axis-axis[-1])/axis[-1]*r["base"][5]
    b=np.asarray(r["res"])
    vals=[]
    for tau in (2.,6.,30.):
        w=np.exp(t/tau)
        A=np.stack((np.ones(len(t)),t),1)
        bias,slope=np.linalg.lstsq(A*w[:,None],drift*w,rcond=None)[0]
        residual=drift-bias-t*slope
        c=slope/2
        # Re-estimate phase velocity conditioned on this independent curvature.
        v=np.sum(w*t*(b-c*t*t))/np.sum(w*t*t)
        v0=r["base"][1]
        c0=r["base"][2]
        vals.extend([bias,slope,(v-v0)/(.2+c0),(c-c0)/(.02+c0),np.sqrt(np.average(residual**2,weights=w))])
    vals.extend([drift[-2],drift[0],np.median(abs(np.diff(drift))),z[-1],np.ptp(z)])
    return np.clip(np.arcsinh(vals),-5.,5.).tolist()


def attach(r,x):
    z=enrich(r)
    z["x"]+=extra(r,x)
    return z


def batches(records):
    # Transform observations in batches, with no future positions included.
    out={}
    for i in range(0,len(records),128):
        group=records[i:i+128]
        data=transform([observed(Satrec.twoline2rv(*pair)) for rec in group for pair in rec["tle"]])
        j=0
        for rec in group:
            n=len(rec["tle"])
            out[rec["id"]]=data[j:j+n,:7]
            j+=n
    return out


if __name__=="__main__":
    for name in ("original","val","later","modern"):
        data=[r for r in read(OLD/(name+".json")) if r["x"][0]>.2]
        if name in ("later","modern"):
            path=OLD/"inputs-2024.json" if name=="modern" else OLD.parent/"transfer-v3/solar-inputs.json"
            tracks=batches(read(path))
        cache={}
        rows=[]
        for r in data:
            key=r["id"],r["origin"]
            if key not in cache:
                if name in ("original","val"):
                    x=np.load(CLEAN/(r["id"]+".npy"))[:,:7]
                    stop=np.searchsorted(x[:,0],r["origin"])+1
                    x=x[stop-len(r["t"]):stop]
                else:
                    x=tracks[r["id"]]
                cache[key]=attach(r,x)["x"]
            rows.append(dict(r,x=cache[key]))
        lock(ROOT/("energy-"+name+".json"),rows)
        print(name,len(rows),flush=True)
