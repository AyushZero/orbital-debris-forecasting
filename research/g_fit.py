"""Matched-budget area selection. Freeze all choices before test propagation."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch
import numpy as np
import torch
from research.g_grid import ROOT, FACTORS, data, rollout, read, load, save_csv, seal, digest, log
from research.area2_fit import tensors, Selector, checkpoint, FAIL_KM
from research.h16 import verify


def fit_seed(name, seed, inputs, costs, train):
    torch.manual_seed(seed)
    net = Selector()
    net.read[-1] = torch.nn.Linear(16,len(FACTORS))
    net.double()
    optimizer = torch.optim.AdamW(net.parameters(),lr=.01,weight_decay=.01)
    path = ROOT/"fit"/f"{name}-{seed}.pt"
    start = 0
    if path.exists():
        state = torch.load(path,weights_only=True)
        net.load_state_dict(state["model"])
        optimizer.load_state_dict(state["optimizer"])
        start = state["epoch"]
    seq, context, mask = inputs
    if name=="context":
        seq = torch.zeros_like(seq)
    for epoch in range(start,120):
        optimizer.zero_grad()
        probs = net(seq[train],context[train],mask[train])
        loss = (probs*costs[train]).sum(1).mean()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
        optimizer.step()
        if (epoch+1)%10==0:
            checkpoint(path,net,optimizer,epoch+1)
    if start<120:
        log(f"G02 {name} seed {seed} complete, 120 epochs. {path}")
    with torch.no_grad():
        return net(seq,context,mask).numpy()


def score(job):
    row, areas = job
    with patch.object(rollout,"OUT",ROOT):
        return rollout.score_one(("test",row,areas))


def main():
    torch.set_num_threads(1)
    verify(ROOT/"inputs.json")
    verify(ROOT/"grid-complete.json")
    rows = load(ROOT/"selection.csv")
    scores = load(ROOT/"grid.csv")
    assert [r["id"] for r in scores]==[r["id"] for r in rows[:288]]
    features = [read((ROOT if r["split"]=="reserved" else data.OUT)/"features"/(r["id"]+".json"))
                for r in rows]
    train = [i for i,r in enumerate(rows) if r["split"]=="fit"]
    assert len(train)==240
    inputs,norm = tensors(features,train)
    seal(ROOT/"fit"/"config.json",dict(script=digest(Path(__file__)),normalization=norm,
         fit_module=digest(Path("research/area2_fit.py")),grid=digest(ROOT/"grid-complete.json")))
    errors = np.array([[float(r[str(i)] or FAIL_KM) for i in range(len(FACTORS))] for r in scores])
    costs = torch.tensor(np.log1p(errors)+.05*np.log(FACTORS)**2)
    scalar = int(costs[train].mean(0).argmin())
    choices = {name:np.full(len(rows),idx) for name,idx in (("prior",2),("four",4),("scalar",scalar))}
    save_csv(ROOT/"training.csv",[dict(factor=f,cost=float(costs[train,i].mean()),
             median_km=float(np.median(errors[train,i]))) for i,f in enumerate(FACTORS)])
    for name in ("context","full"):
        predictions = []
        for seed in range(5):
            probs = fit_seed(name,seed,inputs,costs,train)
            predictions.append(probs)
            choices[f"{name}{seed}"] = probs.argmax(1)
        choices[name] = np.mean(predictions,axis=0).argmax(1)
    selection = [dict(id=r["id"],split=r["split"],cloud=r["cloud"],
                      **{name:float(FACTORS[idx[i]]) for name,idx in choices.items()})
                 for i,r in enumerate(rows)]
    save_csv(ROOT/"choices.csv",selection)
    seal(ROOT/"frozen.json",dict(choices=digest(ROOT/"choices.csv"),scalar=float(FACTORS[scalar]),
         weights={p.name:digest(p) for p in (ROOT/"fit").glob("*.pt")}))
    log(f"G02 decisions frozen. Scalar {FACTORS[scalar]}x. Evaluating 72 reserved IDs.")
    jobs = [(rows[i],{key:float(np.clip(features[i]["prior"]*FACTORS[idx[i]],.002,.2))
                      for key,idx in choices.items()}) for i in range(288,len(rows))]
    with ProcessPoolExecutor(max_workers=4) as pool:
        reserved = list(pool.map(score,jobs))
    reference = {r["id"]:r for r in load(data.REF/"events-30d.csv") if r["status"]=="ok"}
    table = []
    for i,r in enumerate(rows):
        if r["split"]=="fit":
            continue
        err = reserved[i-288]["errors"] if i>=288 else {
            name:float(scores[i][str(idx[i])]) if scores[i][str(idx[i])] else None for name,idx in choices.items()}
        assert float(reference[r["id"]]["epoch"])==float(r["epoch"])
        for method,value in dict(**err,sgp4=float(reference[r["id"]]["error_km"])).items():
            km = FAIL_KM if value is None else value
            baseline = FAIL_KM if err["scalar"] is None else err["scalar"]
            table.append(dict(id=r["id"],cloud=r["cloud"],split=r["split"],method=method,
                              km=km,failed=int(value is None),change_km=km-baseline))
    save_csv(ROOT/"individual.csv",table)
    summary = []
    for split in ("validation","reserved"):
        for method in [*choices,"sgp4"]:
            subset = [r for r in table if r["split"]==split and r["method"]==method]
            medians = {c:np.median([r["km"] for r in subset if r["cloud"]==c]) for c in data.EARLY}
            summary.append(dict(split=split,method=method,mean_median=np.mean(list(medians.values())),
                         **medians,failures=sum(r["failed"] for r in subset),
                         wins=sum(r["change_km"]<0 for r in subset),losses=sum(r["change_km"]>0 for r in subset)))
    save_csv(ROOT/"summary.csv",summary)
    seal(ROOT/"complete.json",{p.as_posix():digest(p) for p in [ROOT/"frozen.json",*ROOT.glob("*.csv")]})
    log("G02 complete. Check summary.csv, individual.csv, choices.csv and training.csv.")


if __name__=="__main__":
    main()
