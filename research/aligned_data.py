"""Reconstruct aligned trajectories from the original object-disjoint histories."""
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
from research.arc_axis import aligned
from research.arc_motion import OUT,read,atomic,np,CLEAN

DEST=OUT.parent/"aligned-v2"


def one(rows):
    r=rows[0]
    path=DEST/"cache"/(r["id"]+"-"+str(r["index"])+".json")
    if path.exists():
        return read(path)
    x=np.load(CLEAN/(r["id"]+".npy"))[:,:7]
    end=np.searchsorted(x[:,0],r["origin"])+1
    x=x[end-len(r["t"]):end]
    assert x[-1,0]==r["origin"] and np.allclose((x[:,0]-x[-1,0])/86400,r["t"])
    hist,states=aligned(x,[s["days"] for s in rows])
    out=[dict(s,**hist,p=p,u=u) for s,(p,u) in zip(rows,states)]
    atomic(path,out)
    return out


if __name__=="__main__":
    (DEST/"cache").mkdir(parents=True,exist_ok=True)
    val=read(OUT/"aligned.json")
    ids={r["id"] for r in val}
    groups=defaultdict(list)
    for f in ("train","extra"):
        for r in read(OUT/(f+".json")):
            assert r["split"]=="train" and r["id"] not in ids
            groups[r["id"],r["index"]].append(r)
    data=[]
    with ProcessPoolExecutor(5) as pool:
        for i,batch in enumerate(pool.map(one,groups.values(),chunksize=4),1):
            data.extend(batch)
            if i%500==0:
                print(i,len(data),flush=True)
    assert len(data)==6695
    atomic(DEST/"train.json",data)
    print(len(data))
