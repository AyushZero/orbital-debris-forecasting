"""Fresh prefix-only panels. Do not consult label eligibility when sampling donors."""
import csv
import sys
from pathlib import Path
import numpy as np
from sgp4.api import Satrec
from research import s08_fit as fit,s08_prefix as pre,s08_score as score,s08_report as report
from research.s08_fit import ROOT,EARLY,load,read,data,save_csv,g,receipt,log,OLD
from research.s07_reserve import DEST,EVENT,START as EVENT_START,rank
from research.s04g_freeze import selection as previous
from debris.prepare import DAY,atomic,utc
from debris.run import prefix


def exclusions():
    prior,_,files = previous()
    files += [DEST/"selected.csv",Path("results/s04g-v1/choices.csv")]
    blocked = {r["id"] for r in prior}
    for p in files:
        if p.name=="manifest.json":
            m = read(p)
            for key in ("train","test","ids"):
                blocked.update(m.get(key,[]))
            for group in m.get("groups",{}).values():
                blocked.update(group)
        elif p.name!="events-30d.csv":
            blocked.update(r["id"] for r in load(p))
    return blocked,files


def features(wanted,paths,folder):
    for path in paths:
        with path.open(encoding="utf-8-sig",newline="") as stream:
            for row in csv.DictReader(stream):
                k = row.get("id") or row["NORAD_CAT_ID"]
                if k not in wanted:
                    continue
                t = float(row["epoch"]) if "epoch" in row else utc(row["EPOCH"])
                if t in wanted[k] and wanted[k][t] is None:
                    s = Satrec.twoline2rv(row.get("one") or row["TLE_LINE1"],row.get("two") or row["TLE_LINE2"])
                    assert s.satnum==int(k)
                    wanted[k][t] = s
    weather = {int(k):v for k,v in read(data.CLEAN/"weather.json").items()}
    for k,sats in wanted.items():
        assert all(sats.values())
        atomic(folder/(k+".json"),data.features(sats,weather))


def prepare(base,clouds,count,source,end):
    dest = base/"selection"
    dest.mkdir(parents=True,exist_ok=True)
    if (dest/"complete.json").exists():
        g.verify(dest/"inputs.json")
        g.verify(dest/"complete.json")
        return
    folder = base/"features"
    folder.mkdir(exist_ok=True)
    blocked,files = exclusions()
    if source:
        g.verify(source/"complete.json")
        paths = [source/"elements.csv"]
        files.append(source/"complete.json")
        tracks = source/"tracks"
        index = {p.stem:clouds[0] for p in tracks.glob("*.npy")}
    else:
        paths = [data.RAW/f"gp-annual-{year}.csv" for year in (2009,2010)]
        tracks = data.CLEAN
        files.append(tracks/"index.json")
        index = read(tracks/"index.json")
    rows,flow,wanted = [],[],{}
    for c in clouds:
        parent = [k for k,v in index.items() if v==c]
        pool = sorted(set(parent)-blocked,key=rank)
        eligible = []
        for k in pool:
            x = np.load(tracks/(k+".npy"))
            info = prefix(x)
            if info is None:
                continue
            t = x[info[0],0]
            if t+31*DAY>=end:
                continue
            eligible.append(k)
            if count is not None and len(eligible)>count:
                continue
            rows.append(dict(id=k,cloud=c,origin=t))
            wanted[k] = dict.fromkeys(x[:info[0]+1,0])
        assert count is None or len(eligible)>=count
        flow.append(dict(cloud=c,tracks=len(parent),outside=len(pool),eligible=len(eligible),
                         chosen=min(count or len(eligible),len(eligible))))
    assert len(rows)==len(wanted) and not set(wanted).intersection(blocked)
    receipt(dest/"inputs.json",[Path(__file__),Path("S08B_PROTOCOL.md"),Path("S08_PROTOCOL.md"),
            Path(data.__file__),Path("research/energy_area.py"),*files,*paths,data.CLEAN/"weather.json",
            *[tracks/(k+".npy") for k in wanted]])
    save_csv(dest/"flow.csv",flow)
    save_csv(base/"prefixes.csv",rows)
    features(wanted,paths,folder)
    receipt(dest/"complete.json",[dest/"inputs.json",dest/"flow.csv",base/"prefixes.csv",*folder.glob("*.json")])
    log(f"S08 {base} {len(rows)} prefixes selected independently of endpoint availability.")


def run(panel):
    for module,stage in ((fit,"model"),(pre,"prefix"),(score,"scores"),(report,"report")):
        receipt_path = fit.ROOT/panel/stage/"complete.json"
        if not receipt_path.exists():
            module.main(panel)
        g.verify(receipt_path)


if __name__=="__main__":
    panel = sys.argv[1]
    if panel=="collision":
        prepare(ROOT/panel,EARLY,32,None,utc("2011-01-01"))
    elif panel=="transfer":
        prepare(ROOT/panel,[EVENT],64,DEST,EVENT_START+120*DAY)
    else:
        raise ValueError(panel)
    run(panel)
