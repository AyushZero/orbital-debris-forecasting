"""Post-score audit. No re-selection or model updates."""
import numpy as np
import torch
from debris.model import MU,R
from debris.run import prefix
from research.s04_fit import ROOT, g, data, read, load, save_csv, selection, FACTORS, log, seal, digest, Path


def main():
    torch.set_num_threads(1)
    for p in ("inputs","frozen","report","scores/inputs","scores/complete"):
        g.verify(ROOT/(p+".json"))
    train,test,_,_ = selection()
    choices = load(ROOT/"choices.csv")
    assert [r["id"] for r in test]==[r["id"] for r in choices]
    features = [read((data.OUT if i<len(train) else ROOT)/"features"/(r["id"]+".json"))
                for i,r in enumerate(train+test)]
    tensors,norm = g.tensors(features,list(range(len(train))))
    assert norm==read(ROOT/"norm.json")
    for name in ("control","tail"):
        preds = []
        for seed in range(5):
            net = g.Selector()
            net.read[-1] = torch.nn.Linear(16,8)
            net.double()
            state = torch.load(ROOT/"fit"/f"{name}-{seed}.pt",weights_only=True)
            assert state["epoch"]==120
            net.load_state_dict(state["model"])
            with torch.no_grad():
                preds.append(net(*tensors).numpy()[len(train):])
        for i,j in enumerate(np.mean(preds,axis=0).argmax(1)):
            area = np.clip(features[len(train)+i]["prior"]*FACTORS[j],.002,.2)
            assert area==float(choices[i][name])
    table = load(ROOT/"scores/individual.csv")
    rows = []
    for r in choices:
        x = data.track(r["cloud"],r["id"])
        y = x[prefix(x)[0],1:7]
        p,v = y[:3],y[3:]
        axis = 1/(2/np.linalg.norm(p)-v@v/MU)
        ecc = np.linalg.norm(np.cross(v,np.cross(p,v))/MU-p/np.linalg.norm(p))
        scores = {s["method"]:s for s in table if s["id"]==r["id"]}
        ctrl = scores["control"]
        if not int(ctrl["failed"]):
            np.testing.assert_allclose(np.linalg.norm([float(ctrl[k]) for k in ("radial","along","normal")]),
                                       float(ctrl["km"]))
        rows.append(dict(id=r["id"],cloud=r["cloud"],perigee_km=(axis*(1-ecc)-R)/1000,
                         apogee_km=(axis*(1+ecc)-R)/1000,failed=int(ctrl["failed"]),
                         control_km=ctrl["km"],fixed_km=scores["fixed"]["km"],
                         area_changed=int(r["control"]!=r["tail"])))
    save_csv(ROOT/"audit.csv",rows)
    seal(ROOT/"audit.json",{p.as_posix():digest(p) for p in [ROOT/"audit.csv",ROOT/"report.json",Path(__file__)]})
    log("S04f Verified frozen sources, fit-only statistics and all ten seed decisions. Saved launch geometry audit.")


if __name__=="__main__":
    main()
