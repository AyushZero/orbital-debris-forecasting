"""Inspect failures with frozen predictions. No model or selection changes."""
from pathlib import Path
import numpy as np
import torch
from research.s13_train import fold, selected, tensors, FIT, EPOCHS, restore
from research.s13_score import ROOT, DATA, DEST, track, environment, setup, integrate, FIXED, o

OUT = ROOT/"audit"


def crossed(r, scores):
    k = r["id"]
    targets = o.read(DATA/(k+".json"))["targets"]
    x = track(r["cloud"],k)
    i = o.prefix(x)[0]
    j = o.label(x,i,30)
    if j is not None:
        targets["30"] = x[j,:7].tolist()
    start = x[i,:7]
    net,weather = setup()
    y = o.elements(torch.tensor(start[1:])).numpy()
    rows = []
    for h,target in targets.items():
        dt = target[0]-start[0]
        env = o.inputs(net,o.context(weather,start,dt,"persistence"))[0] if h=="30" else environment(k)
        for state in ("coupled","short-joint"):
            s = scores[k,h,state]
            z = y.copy()
            z[5] += float(s["shift"])/np.linalg.norm(start[1:4])
            z[0] += float(s["dp"])
            for area in ("coupled","short-joint"):
                a = float(scores[k,h,area]["area"])
                try:
                    end = integrate(z,0.,dt,60.,a,env,FIXED,False)[0]
                    km = np.linalg.norm(o.rtn(o.cartesian(torch.tensor(end)).numpy(),np.array(target[1:7])))
                    failed = 0
                except ArithmeticError:
                    km,failed = o.g.FAIL_KM,1
                if state==area:
                    np.testing.assert_allclose(km,float(s["km"]),rtol=1e-9,atol=1e-6)
                rows.append(dict(id=k,status=r["status"],horizon=h,state=state,area_source=area,
                                 area=a,km=km,failed=failed))
    return rows


@torch.no_grad()
def main():
    torch.set_num_threads(1)
    OUT.mkdir(exist_ok=True)
    paths = [p/(n+".json") for p in (DATA,FIT,DEST,ROOT/"report") for n in ("inputs","complete")]
    folder = FIT/"short-joint-12"
    paths.append(folder/"complete.json")
    for path in paths:
        o.g.verify(path)
    o.receipt(OUT/"inputs.json",paths+[Path(__file__)])
    data,x,norm = fold()
    ids = [i for i,r in enumerate(data) if r["split"]=="train"]
    masked = [r if i in ids else dict(series=[[0.]*7],context=[0.]*13) for i,r in enumerate(data)]
    alt,check = tensors(masked,ids)
    assert norm==check
    net,_,_ = restore(folder/f"epoch-{EPOCHS}.pt","joint",12)
    torch.testing.assert_close(net(*x)[ids],net(*alt)[ids],rtol=0,atol=1e-12)
    support = []
    for label,rows in (("train",[data[i] for i in ids]),("gradient",[r for r in data if selected(r)]),
                       ("collision",[r for r in data if r["split"]=="collision"])):
        for status in ("ok","angle","sparse"):
            support.append(dict(group=label,status=status,n=sum(r["status"]==status for r in rows)))
    scores = {(r["id"],r["horizon"],r["method"]):r for r in o.load(DEST/"individual.csv")}
    rows = []
    for r in data:
        if r["split"]=="collision" and r["status"]!="ok":
            rows.extend(crossed(r,scores))
    sensitivity = []
    for h in ("1","3","7","30"):
        panel = [r for r in scores.values() if r["horizon"]==h and r["method"]=="short-joint"]
        for policy in ("coupled","short-joint","retain_on_rejection"):
            values = []
            for s in panel:
                method = ("short-joint" if s["status"]=="ok" else "coupled") if policy=="retain_on_rejection" else policy
                values.append(float(scores[s["id"],h,method]["km"]))
            sensitivity.append(dict(horizon=h,policy=policy,n=len(panel),median=np.median(values),
                                    p90=np.quantile(values,.9),mean=np.mean(values),maximum=max(values)))
    for name,table in (("support",support),("crossed",rows),("sensitivity",sensitivity)):
        o.save_csv(OUT/(name+".csv"),table)
    o.receipt(OUT/"complete.json",[OUT/"inputs.json",*OUT.glob("*.csv")])


if __name__=="__main__":
    main()
