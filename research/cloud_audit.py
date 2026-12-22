"""Reconcile frozen comparison panels and account for all imported tracks."""
import csv
from collections import Counter
import json
import numpy as np
from research.cloud_panel import OUT,WINDOWS,DAY,save_csv
from research.native_train import groups


def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def audit():
    ledger = read(OUT/"ledger.csv")
    cover = []
    scores = {}
    for panel in ("original","sync"):
        rows = read(OUT/f"{panel}_scores.csv")
        scores[panel] = {(r["id"],int(r["h"])):r for r in rows}
        assert len(rows)==len(scores[panel])
        for h in WINDOWS:
            for cloud in sorted({r["cloud"] for r in rows}):
                x = [r for r in ledger if r["panel"]==panel and r["cloud"]==cloud and int(r["h"])==h]
                c = Counter(r["status"] for r in x)
                y = [r for r in rows if r["cloud"]==cloud and int(r["h"])==h]
                assert len(y)==c["matched"]
                cover.append(dict(panel=panel,h=h,cloud=cloud,total=len(x),
                                  short_or_stale=c["short_or_stale"],missing=c["missing"],
                                  cut=sum(r["cut"]=="1" for r in x),matched=len(y),
                                  in_domain=sum(int(r["in_domain"]) for r in y)))
    save_csv(OUT/"coverage.csv",cover)
    model_rows = json.loads((OUT.parent/"native-v1/rows.json").read_text())
    splits = []
    for cloud,fold in [("fengyun","combined"),("cosmos1408","Cosmos1408"),
                       ("iridium","Collision"),("cosmos2251","Collision")]:
        train,val,_ = groups(model_rows,fold)
        if cloud=="fengyun":
            saved = json.loads((OUT/"fengyun_fold.json").read_text())
            train,val = ([dict(id=k) for k in saved[a]] for a in ("train_ids","validation_ids"))
            fold = "fengyun_excluded"
        keys = {r["id"] for r in ledger if r["cloud"]==cloud and r["status"]=="matched"}
        overlaps = [len(keys & {r["id"] for r in a}) for a in (train,val)]
        assert overlaps==[0,0]
        splits.append(dict(cloud=cloud,fold=fold,train_ids=overlaps[0],validation_ids=overlaps[1]))
    save_csv(OUT/"overlap.csv",splits)
    original = scores["original"]
    for h in (1,7,30,90,180):
        old = read(OUT.parent/f"catalogue-reference/events-{h}d.csv")
        delta = []
        for r in old:
            a = original.get((r["id"],h))
            if r["status"] in ("missing","short_prefix"):
                assert a is None
                continue
            assert float(a["target"])==float(r["epoch"]) and float(a["origin"])==float(r["origin"])
            if r["status"]=="ok":
                delta.append(abs(float(a["sgp4"])-float(r["error_km"])))
            else:
                assert float(a["sgp4"])==20000
        print("GP replay",h,len(delta),max(delta))
    matched = []
    for r in read(OUT.parent/"s25-v1/individual.csv"):
        if r["panel"]!="full" or r["method"]!="coupled":
            continue
        k = r["id"]
        old = json.loads((OUT.parent/f"s20-v1/full/score/{k}.json").read_text())[0]
        a = original.get((k,30))
        if a and float(a["origin"])==old["origin"] and abs(float(a["actual_days"])-old["days"])<1e-9:
            matched.append(dict(**a,baseline="coupled",km=r["km"]))
    print("coupled",len(matched))
    fixed = OUT/"fixed.csv"
    if fixed.exists():
        for r in read(fixed):
            a = original[r["id"],30]
            assert float(a["target"])==float(r["epoch"])
            matched.append(dict(**a,baseline="fixed",km=r["fixed"]))
    save_csv(OUT/"legacy.csv",matched)


if __name__=="__main__":
    audit()
