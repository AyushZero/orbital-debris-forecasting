"""Stage verified development weights for an isolated reordered replay."""
from pathlib import Path
import shutil
from research.s08_extra import main,ROOT
from research.s07_crossfit import g
from research.s04_fit import digest


def stage():
    src = ROOT/"dev/model"
    dest = ROOT/"reordered/dev/model"
    g.verify(src/"complete.json")
    (dest/"fit").mkdir(exist_ok=True,parents=True)
    for name in ["norm.json",*[f"fit/control-{i}.pt" for i in range(5)]]:
        if not (dest/name).exists():
            shutil.copyfile(src/name,dest/name)
        if digest(src/name)!=digest(dest/name):
            raise ValueError(f"Different development weights {name}")


if __name__=="__main__":
    stage()
    main("reordered")
