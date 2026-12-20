"""Export bounded experiment without optimizer data and check every development prediction."""
from hashlib import sha256
import json
import numpy as np
import torch
from research.accuracy_fit import ROOT, SEEDS, EPOCHS, atomic
from research.accuracy_compare import predict, BUNDLE


def main():
    torch.set_num_threads(1)
    digest = lambda p:sha256(p.read_bytes()).hexdigest()
    source = ROOT/"matched.json"
    rows = [r for r in json.loads(source.read_text()) if r["cloud"] in ("cosmos2251","iridium")]
    assert len(rows)==196
    bundle = {"version":1}
    for run in ("fit","guard"):
        path = ROOT/run
        for name,value in json.loads((path/"complete.json").read_text()).items():
            assert digest(path/name)==value
        assert digest(source)==json.loads((path/"config.json").read_text())["data"]
        scores = json.loads((path/"positions.json").read_text())
        for name,physics in (("hybrid",True),("neural",False)):
            if run=="guard":
                bundle[name] = []
                for seed in SEEDS:
                    item = torch.load(path/name/f"{seed}-{EPOCHS}.pt",weights_only=True,map_location="cpu")
                    assert item["physics"]==physics and item["seed"]==seed and item["epoch"]==EPOCHS
                    bundle[name].append({k:v.tolist() for k,v in item["model"].items()})
                predicted = predict(rows,bundle,physics)
            else:
                predicted = predict(rows,path/name,physics)
            np.testing.assert_allclose(predicted,scores[name],atol=1e-9,rtol=0)
            print(run,name,len(predicted),"replayed")
    if BUNDLE.exists():
        assert json.loads(BUNDLE.read_text())==bundle
    else:
        atomic(BUNDLE,bundle)
    print("Bundle SHA256",digest(BUNDLE))


if __name__=="__main__":
    main()
