"""Paired bootstrap by launch and by aligned forecast-cycle blocks."""
from pathlib import Path
import numpy as np
from research.h24_audit import ROOT,OLD,log,verify,load,digest,seal,save_csv
from research.h24_report import SCOPES

B=10000
KEYS=("loss","coverage","radius")
DEST=ROOT/"statistics"


def tensor(rows,base,alt):
    starts=SCOPES["primary"]
    relevant=[r for r in rows if int(r["start"]) in starts and r["method"] in (base,alt)]
    groups=sorted({r["group"] for r in relevant})
    pools={r["group"]:r["pool"] for r in relevant}
    x=np.full((2,len(groups),4,8,4),np.nan)
    for r in relevant:
        s=int(r["start"])
        t=int(r["day"])-s
        assert t%40==0 and 0<=t<320
        j=(int(r["method"]==alt),groups.index(r["group"]),starts.index(s),t//40)
        assert np.isnan(x[j][0])
        x[j]=[float(r[k]) for k in ("n",*KEYS)]
    if not np.isfinite(x).all() or not np.array_equal(x[0,...,0],x[1,...,0]):
        raise ValueError("Incomplete or unpaired windows")
    n=x[0,...,0]
    diff=(x[1,...,1:]-x[0,...,1:])*n[...,None]
    mins=x[1,...,2].min(axis=2)-x[0,...,2].min(axis=2)
    return n,diff,mins,groups,pools


def effects(n,diff,gw,tw):
    # Resample before dividing by the total matched count in each schedule.
    assert len(gw)==len(tw)
    num=np.einsum("bt,gstk->bgsk",tw,diff,optimize=True)
    den=np.einsum("bt,gst->bgs",tw,n,optimize=True)
    return np.einsum("bg,bgk->bk",gw,(num/den[...,None]).mean(axis=2))/gw.sum(axis=1)[:,None]


def bootstrap(n,diff,mins,reps=B):
    rng=np.random.default_rng(2401)
    g=len(n)
    group=rng.multinomial(g,np.ones(g)/g,size=reps)
    gw=np.ones((reps,g))
    tw=np.ones((reps,8))
    launch=effects(n,diff,group,tw)
    yield "launch",np.column_stack([launch,group@mins.mean(axis=1)/g])
    for length in (1,2):
        blocks=8//length
        w=np.repeat(rng.multinomial(blocks,np.ones(blocks)/blocks,size=reps),length,axis=1)
        for label,weights in (("time",gw),("crossed",group)):
            yield label+str(length*40),np.concatenate([
                effects(n,diff,weights[i:i+250],w[i:i+250]) for i in range(0,reps,250)])


def compare(panel,rows,base,alt,intervals,influence):
    n,diff,mins,groups,pools=tensor(rows,base,alt)
    g=len(groups)
    meta=dict(panel=panel,reference=base,method=alt)
    point=np.r_[effects(n,diff,np.ones((1,g)),np.ones((1,8)))[0],mins.mean()]
    for unit,z in bootstrap(n,diff,mins):
        for j,k in enumerate((*KEYS,"minimum")[:z.shape[1]]):
            low,high=np.quantile(z[:,j],[.025,.975])
            intervals.append(dict(**meta,unit=unit,metric=k,estimate=point[j],lower=low,upper=high,
                                  draws=B,groups=g))
    for unit,labels in (("group",groups),("pool",sorted(set(pools.values()))),("cycle",range(8))):
        for label in labels:
            gw=np.ones((1,g))
            tw=np.ones((1,8))
            if unit=="cycle":
                tw[0,label]=0
            else:
                for j,name in enumerate(groups):
                    if (name if unit=="group" else pools[name])==label:
                        gw[0,j]=0
            value=effects(n,diff,gw,tw)[0]
            influence.append(dict(**meta,unit=unit,removed=label,**dict(zip(KEYS,value))))


def main():
    DEST.mkdir(exist_ok=True)
    panels={"eccentric":ROOT/"scores","folds":OLD/"stress/folds","external":OLD/"stress/external"}
    for panel,path in panels.items():
        verify(path/"complete.json")
        folder=DEST/panel
        folder.mkdir(exist_ok=True)
        if (folder/"complete.json").exists():
            verify(folder/"complete.json")
            continue
        rows=load(path/"windows.csv")
        pairs=[("broad",k) for k in ("scaled","plain","history","enhanced","blend","average","support")]
        pairs+=[("plain","enhanced"),("enhanced","scaled"),("full","scaled")]
        if panel!="eccentric":
            pairs=[("full",k) for k in ("average","support","compromise")]
        intervals,influence=[],[]
        for base,alt in pairs:
            compare(panel,rows,base,alt,intervals,influence)
        paths=[Path(__file__),path/"complete.json",ROOT/"inputs.json"]
        for name,table in (("intervals",intervals),("influence",influence)):
            p=folder/(name+".csv")
            save_csv(p,table)
            paths.append(p)
        seal(folder/"complete.json",{p.as_posix():digest(p) for p in paths})
        log(f"H24e {panel} paired resampling complete, {len(pairs)} contrasts.")
    seal(DEST/"complete.json",{p.as_posix():digest(p) for p in DEST.glob("*/complete.json")})


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()
