"""Compare only on matched validation objects. Keep higher degrees experimental."""
from research.decay_fit import ROOT,development,error,predict,summarize,read,lock,torch


if __name__=="__main__":
    torch.set_num_threads(1)
    _,val=development()
    def key(r):
        return (r["id"],r["origin"],r["h"])
    extra={key(r):r for r in read(ROOT/"j16.json")}
    a=[r for r in val if key(r) in extra and r["x"][0]>=.4]
    b=[extra[key(r)] for r in a]
    assert all(abs(r["days"]-s["days"])<1.e-8 for r,s in zip(a,b))
    results=[dict(id=r["id"],h=r["h"],origin=r["origin"],j8=error(p,r["truth"]),
                  j16=error(q,r["truth"]),sgp4=error(r["sgp4"],r["truth"]))
             for r,p,q in zip(a,predict(a,"control"),predict(b,"control"))]
    lock(ROOT/"gravity-errors.json",results)
    summarize(results,("j8","j16","sgp4"))
