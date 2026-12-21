"""Retrospective diagnostics. Position is 3D, rates refer to motion in orbital phase."""
from research.triad_fit import ROOT,torch,np,collect,tensors,load,label,read,save_csv,FAIL


def main():
    torch.set_num_threads(1)
    rows=label(collect("test"))
    scores=read(ROOT/"test.json")
    out=[]
    for arm in ("independent","numerical"):
        x,b,d,p,u=tensors(rows,arm)
        with torch.no_grad():
            vals=[net(x,b,d) for net in load(arm)]
            _,dv,acc=[torch.stack(z).mean(0).numpy() for z in zip(*vals)]
        for r,e,v,a in zip(rows,scores,dv,acc):
            assert (r["uid"],r["h"])==(e["uid"],e["h"])
            out.append(dict(uid=r["uid"],event=r["event"],per=r["per"],arm=arm,h=r["h"],
                            position_km=e[arm],phase_speed_change_error_km_day=abs(v-r["rate"]),
                            phase_accel_error_km_day2=abs(a-r["accel"])))
    save_csv(ROOT/"diagnostics.csv",out)
    for arm in ("independent","numerical"):
        for h in (1,3,7,30):
            group=[r for r in out if r["arm"]==arm and r["h"]==h and r["per"]<445]
            print(arm,h,np.median([list(r.values())[-3:] for r in group],axis=0).round(2))
    for h in (1,3,7,30):
        g=[r for r in scores if r["per"]<445 and r["h"]==h]
        a,b=(np.array([r[m] for r in g]) for m in ("hybrid","sgp4"))
        groups=np.array([r["event"] for r in g])
        ids=[np.flatnonzero(groups==k) for k in sorted(set(groups))]
        diff=[]
        for j in np.random.default_rng(91).integers(len(ids),size=(3000,len(ids))):
            i=np.concatenate([ids[k] for k in j])
            diff.append(np.median(a[i])-np.median(b[i]))
        ok=b!=FAIL
        print(h,len(ids),np.quantile(diff,[.025,.975]).round(2),sum(ok),sum(a<b))


if __name__=="__main__":
    main()
