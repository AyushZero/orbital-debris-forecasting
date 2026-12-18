"""Development support diagnostics. Use only observable prefix features."""
from pathlib import Path
import numpy as np
import torch
from research.s14_train import ROOT, FIT, fold, selected, o
from research.s14_score import DEST

OUT = ROOT/"support"


def main():
    OUT.mkdir(exist_ok=True)
    paths = [p/(key+".json") for p in (FIT,DEST,ROOT/"report") for key in ("inputs","complete")]
    for path in paths:
        o.g.verify(path)
    o.receipt(OUT/"inputs.json",paths+[Path(__file__)])
    data,_,_ = fold()
    objects = []
    for r in data:
        if not selected(r) and r["split"]!="collision":
            continue
        y = o.elements(torch.tensor(r["origin"][1:],dtype=torch.double)).numpy()
        e = np.hypot(y[1],y[2])
        objects.append(dict(id=r["id"],cloud=r["cloud"],split=r["split"],status=r["status"],
                            peri_km=(y[0]/(1+e)-o.R)/1000,ecc=e,
                            prior_loss_m=np.expm1(5*r["context"][4])))
    ranges = []
    for key in ("peri_km","ecc","prior_loss_m"):
        source = [r[key] for r in objects if r["split"]=="train"]
        assert len(source)==35
        lo,hi = min(source),max(source)
        for r in objects:
            r[key+"_outside"] = int(not lo<=r[key]<=hi)
        target = [r for r in objects if r["split"]=="collision"]
        ranges.append(dict(feature=key,minimum=lo,maximum=hi,below=sum(r[key]<lo for r in target),
                           above=sum(r[key]>hi for r in target)))
    o.save_csv(OUT/"objects.csv",objects)
    o.save_csv(OUT/"ranges.csv",ranges)
    o.receipt(OUT/"complete.json",[OUT/"inputs.json",OUT/"objects.csv",OUT/"ranges.csv"])


if __name__=="__main__":
    main()
