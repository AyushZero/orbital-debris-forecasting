"""Seal launch-level splits independently of 2025 outcomes."""
from research import h12,h13,h14,h15,h16,h20
from research.h22_model import ROOT as OLD,TRAIN,Path,read,load,verify,digest,seal,save_csv
from research.h22_history import log

ROOT=Path("results/h23-v1")
POOLS={"H20":h20,"H16":h16,"H12":h12,"H13":h13,"H14":h14,"H15":h15}
EXTERNAL=("H12","H13","H14","H15")


def source(pool):
    return Path("results/h12-v1") if pool=="H12" else POOLS[pool].ROOT


def main():
    ROOT.mkdir(exist_ok=True)
    verify(OLD/"summary.json")
    paths=[Path(__file__),OLD/"summary.json"]
    launches,objects,groups=set(),set(),set()
    split=[]
    for pool,module in POOLS.items():
        src=source(pool)
        paths.extend([src/p for p in ("selected.json","members.csv","2025/elements.csv","2025/extract.json")])
        paths.append(Path(module.__file__))
        assert digest(src/"2025/elements.csv")==read(src/"2025/extract.json")["table"]
        members=load(src/"members.csv")
        for i,g in enumerate(read(src/"selected.json")["groups"]):
            launch=module.GROUPS[g][0]
            ids=[int(r["id"]) for r in members if r["group"]==g]
            if not ids or len(set(ids))!=len(ids) or objects.intersection(ids) or launch in launches or g in groups:
                raise ValueError(f"Overlap or missing members: {pool} {g} {launch}")
            groups.add(g)
            objects.update(ids)
            launches.add(launch)
            fold="external"
            if pool not in EXTERNAL:
                fold=str((i+(3 if pool=="H16" else 0))%5)
                verify(TRAIN/(g+".json"))
                p=TRAIN/(g+".csv")
                assert {int(r["id"]) for r in load(p)}<=set(ids)
                paths.append(p)
            split.append(dict(pool=pool,group=g,launch=launch,members=len(ids),fold=fold))
    p=ROOT/"split.csv"
    save_csv(p,split)
    seal(ROOT/"split.json",{v.as_posix():digest(v) for v in [*paths,p]})
    log(f"H23b Sealed {len(groups)} disjoint launches, {len(objects)} unique member IDs. "
        f"{sum(r['fold']=='external' for r in split)} external groups.")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()
