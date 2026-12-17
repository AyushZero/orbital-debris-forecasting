"""Reuse H12 timing and scoring on a distinct, sealed catalogue inventory."""
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from pathlib import Path
from unittest.mock import patch
import sys
from threadpoolctl import threadpool_limits
from research import h12
from research.confirm_inventory import GROUPS as PREVIOUS, USED
from research.calendar_extract import log, digest, seal, load
from research.catalogue_reference import save_csv
from research.rolling_sgp4 import read

ROOT = Path("results/h14-v1")
from research.h13 import GROUPS as PRIOR
GROUPS = {
    "ops": ("1965-027","OPS 4682 DEB"),
    "delta73": ("1973-086","DELTA 1 DEB"),
    "thorad": ("1974-089","THORAD DELTA 1 DEB"),
    "cz4": ("1999-057","CZ-4 DEB"),
    "sl8": ("1991-009","SL-8 DEB"),
    "cosmos970": ("1977-121","COSMOS 970 DEB"),
    "titan": ("1965-108","TITAN 3C TRANSTAGE DEB"),
    "sl16b": ("1993-016","SL-16 DEB"),
}

def extract(year):
    with patch.object(h12,"OUT",ROOT):
        h12.extract(year)
    return year


def prepare():
    ROOT.mkdir(exist_ok=True)
    paths = [Path(__file__),Path("H14_PROTOCOL.md"),Path("research/h12.py"),Path("research/calendar_data.py"),
             h12.RAW/"satcat.csv",Path("results/h12-v1/members.csv"),Path("results/confirm-v1/members.csv"),
             h12.OLD/"features.csv",Path("results/h13-v2/members.csv")]
    seal(ROOT/"protocol.json",{p.as_posix():digest(p) for p in paths})
    used = USED | {k[0] for k in [*PRIOR.values(),*PREVIOUS.values(),*h12.GROUPS.values()]}
    assert not used.intersection(k[0] for k in GROUPS.values())
    with patch.object(h12,"GROUPS",GROUPS):
        members = h12.membership()
    assert not {r["id"] for r in members}.intersection(r["id"] for r in load(paths[5]))
    # The annual element files use five fixed columns for numerical identifiers.
    for row in members:
        row["id"] = row["id"].zfill(5)
    assert len({r["id"] for r in members}) == len(members)
    for path in (paths[5], paths[6], paths[-1]):
        assert not {r["id"] for r in members}.intersection(r["id"].zfill(5) for r in load(path))
    save_csv(ROOT/"members.csv",members)
    with ProcessPoolExecutor(max_workers=2) as pool:
        for year in pool.map(extract,h12.YEARS):
            log(f"H14b {year} extraction receipt verified.")
    inventory = []
    for year in h12.YEARS:
        data = h12.timing(year,members,h12.tracks(year))
        save_csv(ROOT/str(year)/"timing.csv",data)
        for group in GROUPS:
            rows = [r for r in data if r["group"]==group]
            paired = [r for r in rows if r["status"]=="matched"]
            counts = Counter(r["day"] for r in paired)
            inventory.append(dict(year=year,group=group,ids=len({r["id"] for r in paired}),
                windows=sum(n>=10 for n in counts.values()),**Counter(r["status"] for r in rows)))
    save_csv(ROOT/"inventory.csv",inventory)
    selected = [g for g in GROUPS if all(r["ids"]>=30 and r["windows"]>=4
                                        for r in inventory if r["group"]==g)]
    seal(ROOT/"selected.json",dict(groups=selected,inventory=digest(ROOT/"inventory.csv")))
    log(f"H14b timing screen complete. Selected {selected}.")


def main():
    if not __debug__: raise RuntimeError("Enable assertions")
    action = sys.argv[1]
    with patch.object(h12,"OUT",ROOT),threadpool_limits(limits=1):
        if action=="prepare":
            prepare()
            return
        for path,value in read(ROOT/"protocol.json").items():
            assert digest(Path(path))==value
        if action not in ("2024","2025"): raise ValueError(action)
        if action=="2025":
            assert read(ROOT/"geometry.json")["script"]==digest(Path("research/h14_geometry.py"))
        with patch.object(h12,"log",lambda message:log(message.replace("H12","H14"))):
            h12.forecast(int(action))


if __name__=="__main__":
    main()

