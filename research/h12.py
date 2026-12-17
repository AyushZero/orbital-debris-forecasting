"""H12 timing screen, 2024 calibration, and 2025 replay."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile
import csv
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from research.calendar_data import DAYS, DAY, parse, sample
from research.calendar_fit import raw, scale
from research.calendar_recalibrate import calibration
from research.catalogue_reference import save_csv
from research.confirm_eval import setup, OLD, col, measure, matrix
from research.confirm_inventory import RAW, digest, seal
from research.confirm_times import load
from research.rolling_sgp4 import CLEAN, read, nearest
from research.calendar_extract import log

OUT = Path("results/h12-v1")
GROUPS = {"sl14": ("1991-056", "SL-14 DEB"), "centaur": ("2018-079", "ATLAS 5 CENTAUR DEB"),
          "arabsat": ("2006-006", "BREEZE-M DEB"), "amc14": ("2008-011", "BREEZE-M DEB")}
YEARS = (2024, 2025)


def membership():
    unused = set(GROUPS.values())
    names = {v: k for k, v in GROUPS.items()}
    excluded = {r["id"] for p in (OLD/"features.csv", Path("results/confirm-v1/members.csv"))
                for r in load(p)}
    with (RAW/"satcat.csv").open(encoding="utf-8-sig", newline="") as f:
        members = [dict(id=r["NORAD_CAT_ID"], group=names[key], decay=r["DECAY"])
                   for r in csv.DictReader(f)
                   if (key := (r["INTLDES"][:8], r["SATNAME"].strip())) in unused
                   and r["OBJECT_TYPE"] == "DEBRIS" and r["NORAD_CAT_ID"] not in excluded]
    assert len({r["id"] for r in members}) == len(members)
    assert {r["group"] for r in members} == set(GROUPS)
    return members


def utc(year):
    return datetime(year, 1, 1, tzinfo=timezone.utc).timestamp()


def extract(year):
    folder = OUT/str(year)
    folder.mkdir(exist_ok=True)
    src = RAW/f"tle{year}.txt.zip"
    seal(folder/"sources.json", dict(archive=digest(src), members=digest(OUT/"members.csv")))
    dest = folder/"elements.csv"
    done = folder/"extract.json"
    if done.exists():
        assert read(done)["table"] == digest(dest)
        return
    members = {r["id"]:r for r in load(OUT/"members.csv")}
    ids = {k.encode() for k in members}
    end = {k:datetime.fromisoformat(r["decay"][:10]).replace(tzinfo=timezone.utc).timestamp()+DAY
           for k,r in members.items() if r["decay"]}
    counts = Counter()
    seen = set()
    tmp = dest.with_suffix(".part")
    with ZipFile(src) as archive, tmp.open("w", newline="") as f:
        member, = [item for item in archive.infolist() if not item.is_dir()]
        writer = csv.writer(f)
        writer.writerow(["id","epoch","line1","line2","flag"])
        with archive.open(member) as stream:
            pending = None
            for line in stream:
                if line.startswith(b"1 "):
                    assert pending is None
                    if line[2:7] in ids:
                        pending = line
                elif pending and line.startswith(b"2 "):
                    a, b = pending[:69].decode().rstrip(), line[:69].decode().rstrip()
                    pending = None
                    if min(len(a), len(b)) < 68 or a[2:7] != b[2:7]:
                        counts["malformed"] += 1
                        continue
                    k = a[2:7]
                    t, flag = parse(a,b)
                    if t is None:
                        counts[flag] += 1
                    elif flag != "ok":
                        counts["missing_checksum"] += 1
                    elif not utc(year) <= t < utc(year+1):
                        counts["outside_year"] += 1
                    elif t >= end.get(k, float("inf")):
                        counts["after_decay"] += 1
                    elif (k,t) in seen:
                        counts["duplicate"] += 1
                    else:
                        writer.writerow([k,t,a,b,flag])
                        seen.add((k,t))
            assert pending is None
    tmp.replace(dest)
    seal(done, dict(table=digest(dest), kept=len(seen), exclusions=dict(counts), crc=member.CRC))


def tracks(year):
    by_id = defaultdict(dict)
    folder = OUT/str(year)
    path = folder/"elements.csv"
    assert digest(path) == read(folder/"extract.json")["table"]
    for r in load(path):
        by_id[r["id"]][float(r["epoch"])] = (r["line1"],r["line2"],r["flag"])
    return by_id


def timing(year,members,records):
    table = []
    for r in members:
        k = r["id"]
        t = np.array(sorted(records[k]))
        for d in DAYS:
            cutoff = utc(year)+DAY*d
            i = np.searchsorted(t,cutoff,side="right")-1
            status = "absent" if not len(t) else "stale"
            if i >= 0 and t[i] >= cutoff-3*DAY:
                status = "short"
                if i >= 2 and t[i-2] >= t[i]-14*DAY:
                    status = "matched" if nearest(t,t[i]+30*DAY,DAY) is not None else "missing"
            table.append(dict(group=r["group"],id=k,day=d,status=status))
    return table


def prepare():
    OUT.mkdir(exist_ok=True)
    seal(OUT/"protocol.json",{p.as_posix():digest(p) for p in
         (Path("H12_PROTOCOL.md"),Path(__file__),RAW/"satcat.csv", OLD/"features.csv",
          Path("results/confirm-v1/members.csv"),Path("research/calendar_data.py"))})
    members = membership()
    save_csv(OUT/"members.csv",members)
    inventory = []
    with ProcessPoolExecutor(max_workers=2) as pool:
        for y,_ in zip(YEARS,pool.map(extract,YEARS)):
            log(f"H12b {y} extraction and CRC verified.")
    for y in YEARS:
        data = timing(y,members,tracks(y))
        save_csv(OUT/str(y)/"timing.csv",data)
        for g in GROUPS:
            group = [r for r in data if r["group"]==g]
            paired = [r for r in group if r["status"]=="matched"]
            count = Counter(r["day"] for r in paired)
            inventory.append(dict(year=y,group=g,ids=len({r["id"] for r in paired}),
                windows=sum(n>=10 for n in count.values()),**Counter(r["status"] for r in group)))
    save_csv(OUT/"inventory.csv",inventory)
    selected = [g for g in GROUPS if all(r["ids"]>=30 and r["windows"]>=4
                                        for r in inventory if r["group"]==g)]
    seal(OUT/"selected.json",dict(groups=selected,inventory=digest(OUT/"inventory.csv")))
    log(f"H12b timing screen complete. Selected {selected}.")


def forecast(year):
    meta = read(OUT/"selected.json")
    assert meta["inventory"] == digest(OUT/"inventory.csv")
    groups = meta["groups"]
    if not groups:
        raise ValueError("No candidates passed timing screen")
    folder = OUT/str(year)
    inputs = [OUT/"selected.json", folder/"extract.json", CLEAN/"weather.json", OLD/"complete.json",
              OLD/"fitted.json", OLD/"simple/bstar.joblib", OLD/"audit/history_scale.joblib",
              Path("research/rolling_sgp4.py"),Path("research/sgp4_states.py"),Path("research/phase_ml.py")]
    if year==2025:
        inputs.extend(OUT/"2024"/f"{g}-calibration.json" for g in groups)
    seal(folder/"forecast-inputs.json",{p.as_posix():digest(p) for p in inputs})
    records = tracks(year)
    weather,_,rank,simple,global_cal = setup()
    constant = float(__import__("research.rolling_eval",fromlist=["threshold"]).threshold(col(global_cal,"sgp4")))
    members = load(OUT/"members.csv")
    expected = {(r["id"],int(r["day"])):r["status"] for r in load(folder/"timing.csv")}
    for g in groups:
        path = folder/f"{g}.csv"
        receipt = folder/f"{g}-scores.json"
        if not receipt.exists():
            data = [r for m in members if m["group"]==g
                    for r in sample(year,g,m["id"],records[m["id"]],utc(year),weather)]
            assert all(expected[r["id"],r["day"]] ==
                       ("matched" if r["status"] in ("ok","invalid") else r["status"]) for r in data)
            good = [r for r in data if r["status"]=="ok"]
            model,_,factor = rank["frozen"]
            enhanced = factor*np.maximum(1.,np.expm1(model.predict(matrix(good,rank["frozen"][1]))))
            history = rank["history"][2]*scale(rank["history"][0],good)
            obj = simple["bstar"]
            bstar = obj["factor"]*np.maximum(1.,np.expm1(obj["model"].predict(abs(matrix(good,["bstar"])))))
            for r,e,x,h,b in zip(good,raw(good),enhanced,history,bstar):
                r.update(sgp4=e,sgp4_frozen=x,history_radius=h,bstar_radius=b,global_constant=constant)
            save_csv(path,data)
            seal(receipt,dict(table=digest(path),matched=len(good)))
            log(f"H12 {year} {g} scored {len(good)} pairs.")
        assert read(receipt)["table"] == digest(path)
        if year==2024:
            # Day 40 origins can be up to three days before their calendar cutoff.
            boundary = utc(2025)+37*DAY
            good = [r for r in load(path) if r["status"]=="ok"]
            seal(folder/f"{g}-calibration.json",dict(**calibration(good,boundary),source=digest(path),
                 last_label=max(col(good,"epoch"))))


def main():
    for p,h in read(OUT/"protocol.json").items():
        assert digest(Path(p))==h
    forecast(int(sys.argv[1]))


if __name__=="__main__":
    if sys.argv[1:]==["prepare"]:
        prepare()
    elif sys.argv[1:] in (["2024"],["2025"]):
        with threadpool_limits(limits=1):
            main()
    else:
        raise ValueError("Specify prepare, 2024, or 2025")

