"""Rebuild the portable S13 inference weights and a fabricated TLE demonstration."""
import json
from pathlib import Path
import numpy as np
import torch
from sgp4.api import Satrec, WGS72
from sgp4.exporter import export_tle
from research import s13_train as nn
from research.s16_train import normalize
from research.s12_model import Encoder


def synthetic():
    # Artificial object, 12 successive mean-element snapshots, no catalogue input.
    seed = Satrec()
    epoch = 2459000.5-2433281.5
    n = np.sqrt(398600.8/7000**3)*60
    seed.sgp4init(WGS72,"i",99999,epoch,.00004,0.,0.,.003,.3,1.2,.1,n,.4)
    tle = []
    for day in range(12):
        assert seed.sgp4_tsince(day*1440.)[0]==0
        sat = Satrec()
        sat.sgp4init(WGS72,"i",99999,epoch+day,seed.bstar,0.,0.,seed.em,seed.om%(2*np.pi),
                     seed.im,seed.mm%(2*np.pi),n*(seed.a/seed.am)**1.5,seed.Om%(2*np.pi))
        tle.append(list(export_tle(sat)))
    return dict(description="Artificial mean-element sequence for software checks only.",
                tle=tle,weather_constant=[120.,7.,2.,2.,2.,2.,2.,2.,2.,2.],days=[1,3,7,30])


def main():
    torch.set_num_threads(1)
    train = [r for r in nn.fold()[0] if r["split"]=="train"]
    assert len(train)==41
    folder = Path("examples")
    bundle = {}
    for seed in nn.SEEDS:
        f = nn.FIT/f"short-joint-{seed}"
        nn.o.g.verify(f/"complete.json")
        ckpt = torch.load(f/"epoch-6.pt",weights_only=True)
        assert ckpt["schedule"]=="short" and ckpt["epoch"]==6 and ckpt["seed"]==seed
        norm = ckpt["norm"]
        assert bundle.setdefault("norm",norm)==norm
        params = {k:t.tolist() for k,t in ckpt["model"].items()}
        bundle[str(seed)] = params
        model = Encoder("joint")
        model.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in params.items()})
        prior = {r["id"]:r for r in nn.o.load(f/"choices.csv")}
        with torch.no_grad():
            for r,u in zip(train,model(*normalize(train,norm)).numpy(),strict=True):
                np.testing.assert_allclose(nn.physical(np.array(r["base"]),u),
                    [float(prior[r["id"]][k]) for k in ("shift","dp","area")],atol=1e-10,rtol=0)
    (folder/"s13_inference.json").write_text(json.dumps(bundle,allow_nan=False))
    (folder/"orbit.json").write_text(json.dumps(synthetic(),indent=2))
    print("Replayed both S13 networks on all 41 training prefixes.")


if __name__=="__main__":
    main()
