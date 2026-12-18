"""Score frozen fits against separately simulated forward truth."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import torch
from research.s21_fit import ROOT, FIT, BLOCKS, METHODS, base, terminal, o, seal

DEST = ROOT/"score"


def truth(start,horizon,drag,solar):
    net,weather = base.setup()
    dt = horizon*o.DAY
    env,w = o.inputs(net,o.context(weather,start,dt,"persistence"))
    y = o.elements(torch.tensor(start[1:])).numpy()
    try:
        y = base.integrate(y,0.,dt,30.,base.AREA*solar,base.drag_env(env,drag/solar),w,False)[0]
    except ArithmeticError:
        return None
    return o.cartesian(torch.tensor(y)).numpy()


def score(pred,ref):
    if ref is None:
        return dict(truth_exit=1,pred_exit=int(pred is None),km=None)
    value = o.g.FAIL_KM if pred is None else float(np.linalg.norm(o.rtn(pred,ref)))
    assert np.isfinite(value)
    return dict(truth_exit=0,pred_exit=int(pred is None),km=value)


def one(block):
    h,m = block
    name = f"{h}_{m}"
    file = DEST/(name+".json")
    receipt = DEST/(name+".sha.json")
    if receipt.exists():
        o.g.verify(receipt)
        return o.read(file)
    rows = o.read(FIT/file.name)
    start = terminal(h)
    forecasts,refs,out = {},{},[]
    for horizon in (7,30):
        for r in rows:
            key = (horizon,m*r["future"],r["pressure"])
            if key not in refs:
                refs[key] = truth(start,*key)
            pred_key = (horizon,r["history"])
            if pred_key not in forecasts:
                measured = start.copy()
                measured[1:] = o.adjust(start[1:],r["noise_shift"],r["noise_dp"])
                params = {v["method"]:tuple(v[k] for k in ("shift","dp","drag","solar"))
                          for v in rows if v["case"]==r["case"] and v["method"]!="selected"}
                p = base.forecast(measured,horizon*o.DAY,params)
                p["selected"] = p[r["choice"]]
                forecasts[pred_key] = p
            pred = forecasts[pred_key][r["method"]]
            out.append(dict(**r,horizon=horizon,**score(pred,refs[key])))
    assert len(out)==84
    o.atomic(file,out)
    o.receipt(receipt,[DEST/"inputs.json",file])
    return out


def main():
    DEST.mkdir(exist_ok=True)
    paths = [FIT/"inputs.json",FIT/"complete.json",*sorted(FIT.glob("*.sha.json"))]
    for p in paths:
        o.g.verify(p)
    seal(DEST/"inputs.json",paths+[Path(__file__)])
    with ProcessPoolExecutor(5) as pool:
        rows = sum(pool.map(one,BLOCKS),[])
    assert len(rows)==1008
    o.save_csv(DEST/"individual.csv",rows)
    seal(DEST/"complete.json",[DEST/"inputs.json",DEST/"individual.csv",*DEST.glob("*.sha.json")])
    o.log("S21a2 1008 outcome records sealed, including domain exits.")


if __name__=="__main__":
    main()
