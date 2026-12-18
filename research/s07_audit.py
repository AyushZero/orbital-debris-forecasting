"""Independent weight replay, pair checks and finer-step sensitivity."""
from pathlib import Path
import numpy as np
import torch
from debris.fast_forecast import propagate
from research.s07_crossfit import folds,OLD,FACTORS
from research.s07_orbit import ROOT,data,setup,load,read,receipt,save_csv,g,prefix,label,context,DAY,adjust,atomic
from research.s07_validate import FROZEN,track,guard,METHODS

DEST = ROOT/"checks"


@torch.no_grad()
def weights():
    train = load(OLD/"train.csv")
    dev = {r["id"]:r for r in load(ROOT/"crossfit/choices.csv")}
    fresh = load(FROZEN/"choices.csv")
    split = folds(train)
    features = [read(data.OUT/"features"/(r["id"]+".json")) for r in train]
    features += [read(FROZEN/(r["id"]+".json")) for r in fresh]
    for f in range(4):
        directory = ROOT/"crossfit"/str(f) if f<3 else OLD
        fit = np.flatnonzero(split!=f).tolist()
        held = np.flatnonzero(split==f).tolist() if f<3 else list(range(len(train),len(features)))
        assert not set(fit).intersection(held)
        inputs,norm = g.tensors(features,fit)
        assert norm==read(directory/"norm.json")
        probs = []
        for seed in range(5):
            net = g.Selector()
            net.read[-1] = torch.nn.Linear(16,8)
            net.double()
            state = torch.load(directory/"fit"/f"control-{seed}.pt",weights_only=True)
            assert state["epoch"]==120
            net.load_state_dict(state["model"])
            probs.append(net(*inputs).numpy()[held])
        for i,j in zip(held,np.mean(probs,axis=0).argmax(1)):
            r = dev[train[i]["id"]] if f<3 else fresh[i-len(train)]
            if f<3:
                assert int(r["fold"])==f
            assert int(r["index"])==j
            assert float(r["area"])==np.clip(features[i]["prior"]*FACTORS[j],.002,.2)


def replay(a,by):
    k = a["id"]
    path = DEST/(k+".json")
    if path.exists():
        return read(path)
    x = track(a["cloud"],k)
    i = prefix(x)[0]
    j = label(x,i,30)
    dt = x[j,0]-x[i,0]
    net,weather = setup()
    env = context(weather,x[i],dt,"persistence")
    stops = [*range(DAY,int(dt),DAY),dt]
    rows = []
    for method in ("control","coupled"):
        r = by[k,method]
        state = x[i,1:7]
        if float(r["phase"]) or float(r["dp"]):
            state = adjust(state,float(r["phase"]),float(r["dp"]))
        info = dict(id=k,cloud=a["cloud"],method=method,perigee=a["perigee"],area=r["area"],
                    original=r["km"],failed60=r["failed"])
        for step in (60.,30.):
            last = 0.
            try:
                for t,y in zip(stops,propagate(net,torch.tensor(state),env,float(r["area"]),stops,step)):
                    last = t
                km = float(np.linalg.norm(y[:3].numpy()-x[j,1:4])/1000)
            except ArithmeticError:
                km = None
            info[f"km{int(step)}"] = km
            info[f"days{int(step)}"] = last/DAY
        rows.append(info)
    atomic(path,rows)
    return rows


def main():
    torch.set_num_threads(1)
    DEST.mkdir(exist_ok=True)
    sources = [Path(__file__),Path("debris/fast_forecast.py")]
    for name in ("orbit","early","transfer"):
        for kind in ("inputs","complete","report"):
            p = ROOT/name/(kind+".json")
            g.verify(p)
            sources.append(p)
    for name in ("crossfit","frozen"):
        for kind in ("inputs","complete"):
            p = ROOT/name/(kind+".json")
            g.verify(p)
            sources.append(p)
    receipt(DEST/"inputs.json",sources)
    weights()
    rows,checks = [],[]
    for name in ("early","transfer"):
        audit = load(ROOT/name/"audit.csv")
        table = load(ROOT/name/"individual.csv")
        by = {(s["id"],s["method"]):s for s in table if s["horizon"]=="30"}
        worst = max((r for r in audit if by[r["id"],"guarded"]["failed"]=="0"),
                    key=lambda r:float(by[r["id"],"guarded"]["km"]))
        for a in audit:
            k = a["id"]
            branch = guard(float(a["perigee"]))
            assert a["guard"]==branch
            assert abs(float(by[k,"fixed"]["area"])-.02)<1e-12
            group = [by[k,m] for m in METHODS]
            assert len({s["days"] for s in group})==1
            for s in group:
                if s["failed"]=="0":
                    np.testing.assert_allclose(float(s["km"]),np.linalg.norm(
                        [float(s[col]) for col in ("radial","along","normal")]))
                else:
                    assert float(s["km"])==g.FAIL_KM
            assert by[k,"guarded"]["km"]==by[k,branch]["km"]
            failed = [s["method"] for s in group if s["failed"]=="1"]
            checks.append(dict(id=k,panel=name,branch=branch,failed=" ".join(failed),
                               changed=int(by[k,"guarded"]["km"]!=by[k,"control"]["km"])))
            if a==worst or failed:
                rows.extend(replay(a,by))
    save_csv(DEST/"replay.csv",rows)
    save_csv(DEST/"branches.csv",checks)
    receipt(DEST/"complete.json",[DEST/"inputs.json",DEST/"replay.csv",DEST/"branches.csv",
                                  *[DEST/(k+".json") for k in sorted({r["id"] for r in rows})]])


if __name__=="__main__":
    main()

