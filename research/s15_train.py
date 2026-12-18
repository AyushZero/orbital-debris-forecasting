"""Matched S13 refits on expanded source populations."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch
from research import s12_model as model, s13_train as old
from research.s15_data import o, ROOT, OUT, EXTRA

FIT = ROOT/"fit"
ARMS = ("low","matched")
JOBS = [(a,k) for a in ARMS for k in old.SEEDS]


def fold(arm):
    assert arm in ARMS
    data = old.fold()[0]
    extra = [o.read(EXTRA/(r["id"]+".json")) for r in o.load(EXTRA/"selection.csv") if r["arm"]==arm]
    data.extend(extra)
    source = [i for i,r in enumerate(data) if r["split"]=="train"]
    assert len(source)==63 and len({r["id"] for r in data})==len(data)==168
    assert sum(old.selected(r) for r in data)==57
    x,norm = old.tensors(data,source)
    return data,x,norm


def train(job):
    arm,seed = job
    rows,x,norm = fold(arm)
    extra = {r["id"]:r for r in rows[-22:]}
    original = model.environment
    net,weather = o.setup()

    @lru_cache(None)
    def environment(k):
        if k not in extra:
            return original(k)
        return o.inputs(net,o.context(weather,extra[k]["origin"],8.*o.DAY,"persistence"))[0]

    with patch.object(model,"environment",environment), patch.object(old,"FIT",FIT/arm), \
            patch.object(old,"fold",lambda:(rows,x,norm)):
        history = old.train(("short","joint",seed))
    return [dict(population=arm,**r) for r in history]


def main():
    FIT.mkdir(exist_ok=True)
    files = [d/(s+".json") for d in (old.DATA,old.FIT,EXTRA) for s in ("inputs","complete")]
    files.append(EXTRA/"locked.json")
    for p in files:
        o.g.verify(p)
    o.receipt(FIT/"inputs.json",files+[Path(__file__),Path("research/s13_train.py")])
    info = {a:old.chronology(fold(a)[0])["short"] for a in ARMS}
    assert info["low"]["labels"]==info["matched"]["labels"]
    o.atomic(FIT/"chronology.json",info)
    for arm in ARMS:
        (FIT/arm).mkdir(exist_ok=True)
        o.receipt(FIT/arm/"inputs.json",[FIT/"inputs.json",FIT/"chronology.json"])
    with ProcessPoolExecutor(4) as pool:
        histories = list(pool.map(train,JOBS))
    o.save_csv(FIT/"history.csv",sum(histories,[]))
    o.receipt(FIT/"complete.json",[FIT/"inputs.json",FIT/"chronology.json",FIT/"history.csv",
              *[FIT/a/f"short-joint-{k}/complete.json" for a,k in JOBS]])
    o.log("S15a3 four matched refits and all forecast choices sealed.")


if __name__=="__main__":
    main()
