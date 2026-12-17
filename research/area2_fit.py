"""Energy-anchored Deep Sets selector with training-only normalization and controls."""
from pathlib import Path
import numpy as np
import torch
from torch import nn
from debris.prepare import atomic
from debris.run import fingerprint
from debris.report import read
from research.area2_data import OUT,FACTORS
from research.area2_rollout import grid
from research.tle_pool import records
from research.catalogue_reference import save_csv

EPOCHS=120
FAIL_KM=20000.


class Selector(nn.Module):
    def __init__(self):
        super().__init__()
        self.phi=nn.Sequential(nn.Linear(7,16),nn.Tanh(),nn.Linear(16,12),nn.Tanh())
        self.read=nn.Sequential(nn.Linear(21,16),nn.Tanh(),nn.Linear(16,5))

    def forward(self,x,context,mask):
        pooled=(self.phi(x)*mask).sum(1)/mask.sum(1)
        return self.read(torch.cat([pooled,context],dim=1)).softmax(dim=1)


def tensors(features,train):
    seq=[np.array(f["series"]) for f in features]
    context=np.array([f["context"] for f in features])
    fit_seq=np.vstack([seq[i] for i in train])
    mean,std=fit_seq.mean(0),np.maximum(fit_seq.std(0),1e-6)
    cm,cs=context[train].mean(0),np.maximum(context[train].std(0),1e-6)
    padded=np.zeros((len(seq),max(map(len,seq)),7))
    mask=np.zeros((*padded.shape[:2],1))
    for i,a in enumerate(seq):
        padded[i,:len(a)]=np.clip((a-mean)/std,-5,5)
        mask[i,:len(a)]=1.
    norm=dict(mean=mean.tolist(),std=std.tolist(),context_mean=cm.tolist(),context_std=cs.tolist())
    return (torch.tensor(padded),torch.tensor(np.clip((context-cm)/cs,-5,5)),torch.tensor(mask)),norm


def cost(row):
    km=[float(row[str(i)]) if row[str(i)] else FAIL_KM for i in range(5)]
    return np.log1p(km)+.05*np.log(FACTORS)**2


def checkpoint(path,net,opt,epoch):
    tmp=path.with_suffix(".tmp")
    torch.save(dict(epoch=epoch,model=net.state_dict(),optimizer=opt.state_dict()),tmp)
    tmp.replace(path)


def main():
    torch.set_num_threads(1)
    folder=OUT/"fit"
    folder.mkdir(exist_ok=True)
    rows=records(OUT/"selection.csv")
    scores=records(OUT/"grid/scores.csv")
    assert read(OUT/"grid/complete.json")["n"]==len(scores)==288
    assert [r["id"] for r in scores]==[r["id"] for r in rows if r["split"]!="evaluation"]
    paths=[OUT/"features"/(r["id"]+".json") for r in rows]
    features=[read(p) for p in paths]
    indices={s:[i for i,r in enumerate(rows) if r["split"]==s] for s in ("fit","validation","evaluation")}
    train=indices["fit"]
    val=indices["validation"]
    assert sorted(train+val)==list(range(len(scores))) and len(train)==240 and len(val)==48
    all_x,norm=tensors(features,train)
    cfg=dict(hash=fingerprint([Path(__file__),OUT/"grid/scores.csv",OUT/"selection.csv",Path("research/area2_rollout.py"),*paths]),
             normalize=norm,epochs=EPOCHS,fail_km=FAIL_KM)
    stamp=folder/"manifest.json"
    if stamp.exists() and read(stamp)!=cfg:
        raise ValueError("Fitting inputs changed")
    atomic(stamp,cfg)
    losses=torch.tensor(np.stack([cost(r) for r in scores]))
    inputs=tuple(x[train] for x in all_x)
    target=losses[train]
    scalar=int(target.mean(0).argmin())
    areas=np.stack([grid(f["prior"]) for f in features])
    estimates=[]
    diagnostics=[]
    for seed in range(5):
        torch.manual_seed(seed)
        net=Selector().double()
        opt=torch.optim.AdamW(net.parameters(),lr=.01,weight_decay=.01)
        ck=folder/f"seed{seed}.pt"
        start=0
        if ck.exists():
            cp=torch.load(ck,weights_only=True)
            net.load_state_dict(cp["model"])
            opt.load_state_dict(cp["optimizer"])
            start=cp["epoch"]
        for i in range(start,EPOCHS):
            opt.zero_grad()
            prob=net(*inputs)
            loss=(prob*target).sum(1).mean()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
            opt.step()
            if (i+1)%10==0:
                checkpoint(ck,net,opt,i+1)
        with torch.no_grad():
            prob=net(*all_x)
            pred=np.exp((prob.numpy()*np.log(areas)).sum(1))
            estimates.append(pred)
            result=dict(seed=seed,training_cost=(prob[train]*target).sum(1).mean().item(),
                validation_cost=(prob[val]*losses[val]).sum(1).mean().item(),
                scalar_validation=losses[val,scalar].mean().item(),
                prior_validation=losses[val,2].mean().item(),scalar_factor=float(FACTORS[scalar]))
            diagnostics.append(result)
            save_csv(folder/"diagnostics.csv",diagnostics)
            if start<EPOCHS:
                with Path("TASKS.md").open("a",encoding="utf8") as f:
                    f.write(f"\n- F03 seed {seed} complete, 120 epochs. Grid validation cost {result['validation_cost']:.5f}. {ck}\n")
    ensemble=np.exp(np.mean(np.log(estimates),axis=0))
    shared=float(np.median(ensemble[train]))
    assert np.isfinite(ensemble).all()
    output=[]
    for i,r in enumerate(rows):
        output.append(dict(**r,prior=features[i]["prior"],scalar=areas[i,scalar],shared=shared,ensemble=ensemble[i],
                            **{f"seed{j}":a[i] for j,a in enumerate(estimates)}))
    save_csv(OUT/"estimates.csv",output)
    atomic(OUT/"fit-complete.json",dict(seeds=5,scalar=float(FACTORS[scalar]),shared=shared))
    print(diagnostics)


if __name__=="__main__":
    main()
