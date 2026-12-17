"""Validation-only diagnostic for the identity of the learned correction."""
import numpy as np
import torch
from debris.report import read
from research.area2_fit import Selector, tensors, cost, grid
from research.area2_report import index, save, ROOT, OUT


def shuffled(weights, costs, rng):
    """Keep each object's prior and costs fixed. Reassign entire probability vectors."""
    assert weights.shape==costs.shape and np.allclose(weights.sum(1),1)
    matrix=costs @ weights.T
    order=np.arange(len(costs))
    draws=np.array([matrix[order,rng.permutation(order)].mean() for _ in range(5000)])
    return matrix.diagonal().mean(),matrix.mean(),draws


@torch.no_grad()
def main():
    torch.set_num_threads(1)
    scores=index(ROOT/"grid/scores.csv")
    est=index(ROOT/"estimates.csv")
    keys=list(scores)
    feats=[read(ROOT/"features"/(k+".json")) for k in keys]
    fit=[i for i,k in enumerate(keys) if scores[k]["split"]=="fit"]
    inputs,norm=tensors(feats,fit)
    assert norm==read(ROOT/"fit/manifest.json")["normalize"]
    weights=[]
    for s in range(5):
        model=Selector().double()
        ck=torch.load(ROOT/"fit"/f"seed{s}.pt",weights_only=True)
        assert ck["epoch"]==120
        model.load_state_dict(ck["model"])
        weights.append(model.eval()(*inputs).numpy())
    w=np.mean(weights,axis=0)
    for i,k in enumerate(keys):
        assert abs(np.exp(w[i]@np.log(grid(feats[i]["prior"])))-float(est[k]["ensemble"]))<1e-12
    c=np.stack([cost(scores[k]) for k in keys])
    rng=np.random.default_rng(42)
    rows=[]
    for cloud in sorted({r["cloud"] for r in scores.values()}):
        v=[i for i,k in enumerate(keys) if scores[k]["split"]=="validation" and scores[k]["cloud"]==cloud]
        assert len(v)==16
        actual,expected,samples=shuffled(w[v],c[v],rng)
        rows.append(dict(cloud=cloud,n=len(v),assigned=actual,shuffled_mean=expected,
                         delta=actual-expected,shuffle_q025=np.quantile(samples,.025),
                         shuffle_q975=np.quantile(samples,.975),scalar=c[v,4].mean(),
                         top_weight=w[v,4].mean(),top_choice=int(sum(w[v].argmax(1)==4))))
    assert len(rows)==3
    OUT.mkdir(exist_ok=True)
    save("specificity",rows)


if __name__=="__main__":
    main()
