"""Verify chronological decisions, exclusions and score coverage across S08."""
from pathlib import Path
import numpy as np
import torch
from research.s08_fit import ROOT,OLD,data,FACTORS,g,load,read,receipt,save_csv,log
from research.s08_prefix import METHODS,decide
from research.s08_run import exclusions
from research.s08_extra import order
from research.s07_reserve import rank
from research.s08_reordered import stage

PANELS = ("dev","collision","transfer","strict/transfer","inclusive/transfer",
          "reordered/collision","repeat2024/transfer")
DEST = ROOT/"checks"


@torch.no_grad()
def validate_weights(base):
    train = load(base/"model/train.csv")
    rows = load(base/"model/choices.csv")
    assert len(rows)==len({r["id"] for r in rows})
    assert not {r["id"] for r in train}.intersection(r["id"] for r in rows)
    gap = min(float(r["origin"]) for r in rows)-max(float(r["epoch"]) for r in train)
    assert gap>0
    model = ROOT/"dev/model" if len(train)==41 else OLD
    folder = data.OUT/"features" if base==ROOT/"dev" else base/"features"
    features = [read(data.OUT/"features"/(r["id"]+".json")) for r in train]
    features.extend(read(folder/(r["id"]+".json")) for r in rows)
    tensors,norm = g.tensors(features,list(range(len(train))))
    assert norm==read(model/"norm.json")==read(base/"model/norm.json")
    probs = []
    for seed in range(5):
        net = g.Selector()
        net.read[-1] = torch.nn.Linear(16,8)
        net.double()
        state = torch.load(model/"fit"/f"control-{seed}.pt",weights_only=True)
        assert state["epoch"]==120
        net.load_state_dict(state["model"])
        probs.append(net(*tensors).numpy()[len(train):])
    for i,j in enumerate(np.mean(probs,axis=0).argmax(1)):
        r = rows[i]
        assert int(r["index"])==j
        assert float(r["area"])==np.clip(features[len(train)+i]["prior"]*FACTORS[j],.002,.2)
    return gap/86400,len(train)


def main():
    torch.set_num_threads(1)
    DEST.mkdir(exist_ok=True)
    stage()
    files = [Path(__file__),Path("research/s08_reordered.py")]
    blocked,_ = exclusions()
    seen = set()
    stats,summary,pairs,coverage = [],[],[],[]
    for panel in PANELS:
        base = ROOT/panel
        folders = ["model","prefix","scores","report"]
        if panel!="dev":
            folders.append("selection")
        paths = [base/k/(j+".json") for k in folders for j in ("inputs","complete")
                 if j!="inputs" or k!="report"]
        if "/" in panel:
            paths += [base/"protocol.json",base/"complete.json"]
        for path in paths:
            g.verify(path)
        files.extend(paths)
        gap,n = validate_weights(base)
        entries = read(base/"prefix/decisions.json")
        ids = {r["id"] for r in entries}
        if panel!="dev":
            assert not ids.intersection(blocked)
        if panel!="inclusive/transfer":
            assert not ids.intersection(seen)
        seen.update(ids)
        if panel!="dev":
            key = order if panel in ("reordered/collision","repeat2024/transfer") else rank
            for cloud in {r["cloud"] for r in entries}:
                seq = [r["id"] for r in entries if r["cloud"]==cloud]
                assert seq==sorted(seq,key=key)
        records = [read(base/"prefix"/(r["id"]+".json")) for r in entries]
        lookup = {r["id"]:r for r in records}
        scores = load(base/"scores/individual.csv")
        by = {(s["id"],s["horizon"],s["method"]):s for s in scores}
        assert len(scores)==len(by)
        peers = 0
        for r in entries:
            k = r["id"]
            assert r==decide(lookup[k],records)
            for other in r["peers"]:
                p = lookup[other]
                assert other!=k and p["cloud"]==r["cloud"] and p["info"]["status"]=="ok"
                assert p["available"]<=r["origin"] and p["origin"]<=p["available"]
                peers += 1
            for h in ("7","30"):
                if (k,h,"fixed") not in by:
                    continue
                for m in METHODS:
                    s = by[k,h,m]
                    dp = r["params"][m]
                    assert float(s["area"])==r["area"]*(1+dp[2])
                    assert float(s["origin"])==r["origin"]<float(s["epoch"])
                    assert abs(float(s["days"])-int(h))<=(1 if h=="30" else .5)
                    assert (s["failed"]=="1")== (float(s["km"])==g.FAIL_KM)
        stats.append(dict(panel=panel,train=n,gap_days=gap,prefixes=len(ids),donor_links=peers,
                          scores=len(scores),failures=sum(int(s["failed"]) for s in scores)))
        for h in ("7","30"):
            matches = [r for r in entries if (r["id"],h,"fixed") in by]
            for c in sorted({r["cloud"] for r in entries}):
                part = [r for r in matches if r["cloud"]==c]
                coverage.append(dict(panel=panel,cloud=c,horizon=h,total=sum(r["cloud"]==c for r in entries),
                    matches=len(part),supported=sum(r["info"]["status"]=="ok" and len(r["peers"])>=3 for r in part),
                    no_donors=sum(len(r["peers"])<3 for r in part),fallback=sum(r["info"]["status"]!="ok" for r in part),
                    low=sum(r["info"]["perigee"]<500 for r in part),
                    high_curvature=sum(abs(r["info"].get("curvature",0))>5 for r in part),
                    changed=sum(by[r["id"],h,"individual"]["area"]!=by[r["id"],h,"shared"]["area"] for r in part)))
        summary.extend(dict(panel=panel,**r) for r in load(base/"report/summary.csv") if r["cloud"]=="macro")
        pairs.extend(dict(panel=panel,**r) for r in load(base/"report/pairs.csv"))
    for sub in ("micro_checked","micro_inclusive","rank","failures","weather"):
        p = ROOT/sub/"complete.json"
        g.verify(p)
        files.append(p)
    for name,items in (("audit",stats),("coverage",coverage),("summary",summary),("pairs",pairs)):
        p = DEST/(name+".csv")
        save_csv(p,items)
        files.append(p)
    receipt(DEST/"complete.json",files)
    log(f"S08d verified {sum(r['scores'] for r in stats)} scores across seven panels including sensitivity runs.")


if __name__=="__main__":
    main()
