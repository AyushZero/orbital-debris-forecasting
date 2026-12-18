"""Run frozen S08 functions with an isolated panel directory and source."""
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import sys
import numpy as np
from research import s08_run as driver
from research.s08_run import ROOT,fit,pre,score,report,DEST,EVENT,EVENT_START,DAY,EARLY,utc,receipt,load
from research.s08_import import MICRO,SOURCE,START
from research.s08_lengths import INCLUSIVE


def order(k):
    return sha256(("S08-independent-order-v1/"+k).encode()).digest()


def extra_exclusions():
    blocked,files = original()
    for name in ("collision","transfer"):
        p = ROOT/name/"prefixes.csv"
        files.append(p)
        blocked.update(r["id"] for r in load(p))
    return blocked,files


original = driver.exclusions


class FitPaths:
    def __init__(self,root):
        self.root = root

    def __truediv__(self,key):
        return (ROOT if key=="dev" else self.root)/key


def get_micro(source,cloud,k):
    assert cloud==MICRO
    return np.load(source/"tracks"/(k+".npy"))


def worker(root,source):
    pre.ROOT = score.ROOT = root
    if source in (SOURCE,INCLUSIVE):
        pre.track = score.track = partial(get_micro,source)


def main(name):
    root = ROOT/name
    if name in ("strict","inclusive"):
        source = SOURCE if name=="strict" else INCLUSIVE
        panel,clouds,count,end = "transfer",[MICRO],None,START+240*DAY
    elif name=="reordered":
        source,panel,clouds,count,end = None,"collision",EARLY,48,utc("2011-01-01")
    elif name=="repeat2024":
        source,panel,clouds,count,end = DEST,"transfer",[EVENT],64,EVENT_START+120*DAY
    else:
        raise ValueError(name)
    base = root/panel
    base.mkdir(exist_ok=True,parents=True)
    receipt(base/"protocol.json",[Path(__file__),Path("S08_SUPPLEMENT.md"),Path(driver.__file__),
                                   *[Path(m.__file__) for m in (fit,pre,score,report)]])
    ranking = order if name in ("reordered","repeat2024") else driver.rank
    with patch.object(driver,"rank",ranking),patch.object(driver,"exclusions",extra_exclusions):
        driver.prepare(base,clouds,count,source,end)
    pool = partial(ProcessPoolExecutor,initializer=worker,initargs=(root,source))
    with (patch.object(fit,"ROOT",FitPaths(root)),patch.object(report,"ROOT",root),
          patch.object(pre,"ROOT",root),patch.object(score,"ROOT",root),
          patch.object(pre,"ProcessPoolExecutor",pool),patch.object(score,"ProcessPoolExecutor",pool),
          patch.object(pre,"EVENT",clouds[0] if source else EVENT),
          patch.object(pre,"DEST",source or DEST)):
        driver.run(panel)
    receipt(base/"complete.json",[base/"protocol.json",*[base/d/"complete.json"
            for d in ("selection","model","prefix","scores","report")]])


if __name__=="__main__":
    main(sys.argv[1])
