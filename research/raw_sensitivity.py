"""Paired retrospective sensitivity. Keep original forecasts and model selection frozen."""
from research.raw_cv import ROOT,FOLDS,collect,split,tensor,model,position,torch,json,np,csv,reference
from research.raw_periodic import instantaneous


@torch.no_grad()
def main():
    torch.set_num_threads(1)
    rows=collect()
    scores=[]
    for event in FOLDS:
        _,val,test=split(rows,event)
        data=json.loads((ROOT/(event+".json")).read_text())
        for label,group in (("validation",val),("test",test)):
            x=tensor([r["x"] for r in group])
            state=tensor([r["state"] for r in group])
            inp=((x-tensor(data["mu"]))/tensor(data["sd"])).clamp(-4,4)
            out=[]
            for weights in data["nets"]:
                net=model()
                net.load_state_dict({k:tensor(v) for k,v in weights.items()})
                out.append(net(inp))
            p=position(state,torch.stack(out).median(0).values)
            q=instantaneous(p,state)
            for r,u,v in zip(group,p.numpy(),q.numpy()):
                y,sgp4=reference(r)
                scores.append(dict(fold=event,split=label,id=r["id"],h=r["h"],sgp4=sgp4,
                                   mean=np.linalg.norm(u-y),periodic=np.linalg.norm(v-y)))
    with (ROOT/"periodic.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=scores[0])
        w.writeheader()
        w.writerows(scores)
    for label in ("validation","test"):
        for h in (1,3,7):
            a=np.array([[r[k] for k in ("sgp4","mean","periodic")] for r in scores if r["h"]==h and r["split"]==label])
            print(label,h,len(a),np.median(a,0),np.mean(a,0),sum(a[:,2]<a[:,1]))


if __name__=="__main__":
    main()
