"""ESA dSGP4 on near-Earth batches. Compare in TEME, return GCRS for common scoring."""
import sys
from contextlib import contextmanager
from functools import lru_cache
from research.prop_arcs import ROOT,Satrec,read,Path
from research.triad_prepare import transform,np,torch
sys.path.insert(0,str((ROOT/"vendor").resolve()))
previous=torch.get_default_dtype()
import dsgp4
torch.set_default_dtype(previous)
from dsgp4.util import get_gravity_constants


@contextmanager
def precision():
    prior=torch.get_default_dtype()
    try:
        torch.set_default_dtype(torch.float64)
        yield
    finally:
        torch.set_default_dtype(prior)


def elements(pair):
    s=Satrec.twoline2rv(*pair)
    return [s.bstar,s.ndot,s.nddot,s.ecco,s.argpo,s.inclo,s.mo,s.no_kozai,s.nodeo,
            (s.jdsatepoch-2433281.5)+s.jdsatepochF]


@precision()
def orbit(e,d,correction=None):
    # Reinitialize drag-dependent secular and periodic coefficients after correcting inputs.
    b,nd,ndd,ec,arg,i,m,n,node,epoch=e.unbind(1)
    if correction is not None:
        beta,delta_n,delta_m=correction.unbind(1)
        b=b*beta.exp()
        n=n+delta_n/(6800*1440)
        m=m+delta_m/6800
    batch=object.__new__(dsgp4.TLE)
    batch._data={}
    dsgp4.sgp4init_batch(get_gravity_constants("wgs-72"),"i","0",epoch,
                         b,nd,ndd,ec,arg,i,m,n,node,batch)
    state=dsgp4.sgp4_batched(batch,d*1440)
    pv=state.reshape(len(d),2,3) if len(d)>1 else state.T.unsqueeze(0)
    return pv


def frame(rows,p):
    if torch.is_tensor(p):
        p=p.detach().numpy()
    ok=np.isfinite(p).all(1)&(np.linalg.norm(p,axis=1)>6378.135)
    arr=transform([(r["epoch"],*x,0.,0.,0.,0.) for r,x in zip(rows,np.where(ok[:,None],p,0.))])
    return [(v[1:4]/1000).tolist() if good else None for v,good in zip(arr,ok)]


@lru_cache(None)
def published():
    net=dsgp4.mldsgp4(hidden_size=35).double()
    net.load_state_dict(torch.load(ROOT/"esa.pth",map_location="cpu",weights_only=True))
    return net.eval()


@precision()
def benchmark(rows):
    pairs=[r["pair"] for r in rows]
    d=torch.tensor([r["days"] for r in rows],dtype=torch.double)
    e=torch.tensor([elements(p) for p in pairs],dtype=torch.double)
    raw=orbit(e,d)[:,0]
    model=published()
    output=model([dsgp4.TLE(pair) for pair in pairs],d*1440)
    return frame(rows,raw),frame(rows,output[:,:3]*model.normalization_R)


if __name__=="__main__":
    torch.set_num_threads(1)
    src=ROOT.parent/"triad-v1"
    pairs={r["uid"]:r["tle"][-1] for r in read(src/"arcs-2007.json")}
    rows=[dict(r,pair=pairs[r["uid"]]) for r in read(src/"geometry-2007.json") if r["split"]=="train" and r["sgp4"]][:64]
    raw,ml=benchmark(rows)
    print(np.percentile([np.linalg.norm(np.subtract(p,r["sgp4"])) for p,r in zip(raw,rows)],[0,50,100]))
    e=torch.tensor([elements(r["pair"]) for r in rows])
    d=torch.tensor([r["days"] for r in rows])
    c=torch.zeros(len(rows),3,requires_grad=True)
    orbit(e,d,c)[:,0,1].mean().backward()
    print(c.grad.abs().mean(0))
