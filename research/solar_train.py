"""Expanded training population. Lock weights before separate 2024 parent scoring."""
from research.solar_features import process,ROOT,read,torch,np,lock,tf,features
from research.transfer_issue import nets,shift,save_csv,digest,Path,FAIL
from research.transfer_fit import pack,distance,fit
from research.transfer_geometry import observed,transform,Satrec
from research.arc_robust import load

CONF=ROOT/"confirmation"


def train():
    base=read(ROOT/"encoded.json")
    later=process(ROOT/"solar.json",ROOT/"solar-encoded.json")
    added=[r for r in later if r["split"]=="train"]
    val=[r for r in later if r["split"]=="validation"]
    rows=base+added
    assert all(r["split"]=="train" for r in rows)
    assert not {r["id"] for r in rows}&{r["id"] for r in val}
    assert not {r["id"] for r in rows}&{r["id"] for r in read(CONF/"inputs.json")}
    print("train, extra, validation",len(rows),len(added),len(val),flush=True)
    weights=[{k:v.tolist() for k,v in fit(rows,s).state_dict().items()} for s in (51,52,53)]
    lock(ROOT/"solar-model.json",weights)
    x,d,v,a,p,u,q=pack(val)
    results=[dict(id=r["id"],h=r["h"],cloud=r["cloud"],sgp4=FAIL if r["sgp4"] is None else
             float(np.linalg.norm(np.array(r["sgp4"])-r["truth"]))) for r in val]
    for name in ("all","solar-model"):
        s=shift(nets(name),x,d,v,a)
        for r,e in zip(results,distance(s,p,u,q).tolist()):
            r[name]=e
    lock(ROOT/"solar-validation.json",results)
    summarize(results,["all","solar-model","sgp4"])


def summarize(results,names):
    for h in (7,30):
        sub=[r for r in results if r["h"]==h]
        groups=np.array([r["cloud"] for r in sub])
        b=np.array([r["sgp4"] for r in sub])
        for name in names:
            e=np.array([r[name] for r in sub])
            print(h,name,len(e),np.round([np.median(e),e.mean(),np.quantile(e,.9),sum(e<b),sum(e==FAIL)],3),
                "parents",sum(np.median(e[groups==c])<np.median(b[groups==c]) for c in set(groups)),len(set(groups)),flush=True)


def confirm():
    paths=[CONF/"geometry.json",CONF/"labels.json",ROOT/"solar-model.json",ROOT/"all.json",Path(__file__)]
    lock(CONF/"seal.json",dict(model="solar-model",files={str(p):digest(p) for p in paths}))
    from research.transfer_issue import position
    issued=[]
    for r in read(CONF/"geometry.json"):
        z=tf.augment(r)
        issued.append(dict(id=r["id"],h=r["h"],cloud=r["cloud"],sgp4=r["sgp4"],
            expanded=position(z,"solar-model"),original=position(z,"all"),
            previous=position(features(r,tf.weather()),"tail")))
    lock(CONF/"predictions.json",issued)
    labels=read(CONF/"labels.json")
    states=transform([observed(Satrec.twoline2rv(*labels[r["id"]][str(r["h"])])) for r in issued])
    names=["expanded","original","previous","sgp4"]
    scores=[]
    for r,y in zip(issued,states):
        e={name:FAIL if r[name] is None else float(np.linalg.norm(y[1:4]/1000-r[name])) for name in names}
        scores.append(dict(id=r["id"],h=r["h"],cloud=r["cloud"],**e))
    lock(CONF/"errors.json",scores)
    summarize(scores,names)


if __name__=="__main__":
    torch.set_num_threads(1)
    train()
    confirm()
