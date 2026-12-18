"""S15 paired training-only source expansion."""
import csv
from pathlib import Path
import numpy as np
from sgp4.api import Satrec
from research.s15_audit import o, OUT, ROOT, RAW, CUT, matches, utc
from research.s11_origin import fit,historical

EXTRA = ROOT/"data"


def pairs(rows):
    pool = [r for r in rows if r["status"]=="eligible" and not int(r["blocked"]) and not int(r["original"])]
    low = sorted([r for r in pool if float(r["peri"])<350],key=lambda r:int(r["id"]))
    controls = [r for r in pool if 445<=float(r["peri"])<=870]
    result = []
    for j,r in enumerate(low):
        c = min((s for s in controls if s["labels"]==r["labels"]),
                key=lambda s:(abs(int(s["n"])-int(r["n"])),abs(float(s["origin"])-float(r["origin"])),int(s["id"])))
        controls.remove(c)
        result.extend([dict(**s,pair=j,arm=a) for a,s in (("low",r),("matched",c))])
    return result


def main():
    EXTRA.mkdir(exist_ok=True)
    files = [OUT/"inputs.json",OUT/"complete.json"]
    for p in files:
        o.g.verify(p)
    files += [Path(__file__),Path("S15_PROTOCOL.md"),Path("research/area2_data.py"),
              Path("research/energy_area.py"),Path("research/s11_origin.py"),o.data.CLEAN/"weather.json"]
    o.receipt(EXTRA/"inputs.json",files)
    rows = pairs(o.load(OUT/"coverage.csv"))
    ids = {r["id"] for r in rows}
    blocked = set(o.read(Path("results/s10-v1/audit/blocked.json")))
    assert len(ids)==len(rows)==44 and not blocked.intersection(ids)
    o.save_csv(EXTRA/"selection.csv",rows)
    o.atomic(EXTRA/"blocked.json",sorted(blocked|ids))
    o.receipt(EXTRA/"locked.json",[EXTRA/f for f in ("inputs.json","selection.csv","blocked.json")])
    wanted,tracks = {},{}
    for k in ids:
        x = np.load(o.data.CLEAN/(k+".npy"))
        tracks[k] = x = x[x[:,0]<CUT]
        wanted[k] = dict.fromkeys(x[:o.prefix(x)[0]+1,0])
    for path in RAW:
        with path.open(encoding="utf-8-sig",newline="") as stream:
            for item in csv.DictReader(stream):
                k = item["NORAD_CAT_ID"]
                if k not in ids:
                    continue
                t = utc(item["EPOCH"])
                if t in wanted[k] and wanted[k][t] is None:
                    sat = Satrec.twoline2rv(item["TLE_LINE1"],item["TLE_LINE2"])
                    assert str(sat.satnum)==k
                    wanted[k][t] = sat
    net,weather = o.setup()
    audit = []
    for r in rows:
        k = r["id"]
        path = EXTRA/(k+".json")
        if not path.exists():
            x = tracks[k]
            i = o.prefix(x)[0]
            part = x[:i+1]
            f = o.data.features(wanted[k],weather)
            np.testing.assert_allclose(np.array(f["series"])[:,0],(part[:,0]-part[-1,0])/(14*o.DAY))
            status,_,area,d = fit(part,part[:,0]-part[0,0],o.inputs(net,historical(part,weather)))
            base = [float(d[0]),float(d[1]),float(area)]
            targets = {h:x[j,:7].tolist() for h,j in matches(x,i).items()}
            assert "".join(targets)==r["labels"] and float(r["origin"])==x[i,0]
            o.atomic(path,dict(id=k,cloud="fengyun",split="train",status=status,base=base,
                               series=f["series"],context=f["context"]+base+[int(status=="ok")],
                               origin=x[i,:7].tolist(),targets=targets,estimate=f["estimate"]))
        item = o.read(path)
        audit.append(dict(**r,fit=item["status"],estimate=item["estimate"],
                          loss_m=np.expm1(item["context"][4]*5)))
    o.save_csv(EXTRA/"audit.csv",audit)
    o.receipt(EXTRA/"complete.json",[EXTRA/"locked.json",EXTRA/"audit.csv",*[EXTRA/(k+".json") for k in sorted(ids)]])
    o.log("S15a2 verified 22 matched training pairs and union exclusions.")


if __name__=="__main__":
    main()
