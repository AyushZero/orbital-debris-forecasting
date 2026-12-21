"""Retest earlier full Cartesian domain exits without changing scored forecasts."""
from research.xyz_predict import ROOT,read,torch,np,geometry,encode,enrich,setup,weights,FAIL,lock
from research.energy_prepare import history,DAY
from research.cartesian_ode import xyz


if __name__=="__main__":
    torch.set_num_threads(1)
    bad=[r for r in read(ROOT/"audit-full/replay.json") if r["direct"]==FAIL]
    inputs={(y,r["id"]):r for y in (2022,2024) for r in read(ROOT/f"inputs-{y}.json")}
    net=weights(ROOT/"direct-full/weights.json")
    out=[]
    for r in bad:
        rec=inputs[r["year"],r["id"]]
        d=(rec["epochs"][str(r["h"])]-rec["origin"])/DAY
        row=enrich(encode(geometry(history(rec),[d])[0]))
        rot,y,*args=setup(row)
        a,b=net(torch.tensor(row["x"],dtype=torch.double)).detach().numpy()
        _,_,c,_,axis,speed=row["base"]
        y[3:]*=1-a*(1+min(6,c))/(3*speed)*(speed*1000/DAY)**2/(y[3:]@y[3:])
        result={}
        for dt in (120.,60.,30.):
            result[str(dt)]=xyz((rot,y,*args),d,np.exp(.45*b),step=dt) is None
        assert result["120.0"]
        out.append(dict(id=r["id"],h=r["h"],failed=result))
    lock(ROOT/"audit-full/steps.json",out)
    print(len(out),[sum(z["failed"][k] for z in out) for k in result])
