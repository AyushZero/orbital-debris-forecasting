"""Fit gradient-boosted residual and direct Transformer comparators on pilot training clouds."""
import json
from pathlib import Path
import joblib
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
import torch
from torch import nn

from debris.model import Hybrid, R
from debris.prepare import CLEAN, DAY, atomic
from debris.run import HORIZONS, forecast, matches, prefix

MAX_STATES = 48


def sequence(track, i, elapsed_days):
    states = track[max(0,i-MAX_STATES+1):i+1]
    time = (states[:,0]-track[i,0])/(14*DAY)
    return np.column_stack((time,states[:,1:4]/R,states[:,4:7]/8000,
                            np.arcsinh(states[:,7]*1e4),np.full(len(states),elapsed_days/180)))


def padded(sequences):
    shape = (len(sequences),MAX_STATES,sequences[0].shape[-1])
    tensor = torch.zeros(shape)
    mask = torch.ones(shape[:2],dtype=torch.bool)
    for i, seq in enumerate(sequences):
        tensor[i,:len(seq)] = torch.as_tensor(seq,dtype=torch.float32)
        mask[i,:len(seq)] = False
    return tensor,mask


class Transformer(nn.Module):
    def __init__(self):
        super().__init__()
        self.project = nn.Linear(9,24)
        layer = nn.TransformerEncoderLayer(24,2,48,dropout=0.,batch_first=True)
        self.encoder = nn.TransformerEncoder(layer,2,enable_nested_tensor=False)
        self.readout = nn.Linear(24,3)

    def forward(self, x, mask):
        hidden = self.encoder(self.project(x),src_key_padding_mask=mask)
        last = (~mask).sum(-1)-1
        return self.readout(hidden[torch.arange(len(last)),last])


def collect(keys, model_dir, label, config, weather):
    examples = {h:[] for h in HORIZONS}
    model_dir.mkdir(exist_ok=True,parents=True)
    for key in keys:
        track = np.load(CLEAN/f"{key}.npy")
        info = prefix(track)
        if info is None:
            continue
        i,_ = info
        file = model_dir/f"{key}.json"
        if label=="train":
            forecast(Hybrid("fixed",reference=config["reference"]),track,weather,
                     "persistence",config["step"],file,fast=config["fast"])
        predictions = json.loads(file.read_text())
        for h,j in matches(track,i):
            item = predictions[str(h)]
            days = (track[j,0]-track[i,0])/DAY
            seq = sequence(track,i,days)
            fixed = np.array(item["position_m"])/R if item["status"]=="ok" else None
            features = None if fixed is None else np.r_[seq.mean(0),seq.std(0),seq[-1],fixed]
            examples[h].append(dict(id=key,seq=seq,fixed=fixed,features=features,target=track[j,1:4]/R))
    return examples


def fit_models(train,test,h,out,seed):
    scores = {"eligible_train":len(train),"labelled_test":len(test)}
    if not train or not test:
        return scores
    torch.manual_seed(seed)
    model = Transformer()
    opt = torch.optim.AdamW(model.parameters(),lr=.002)
    x,mask = padded([r["seq"] for r in train])
    y = torch.as_tensor(np.stack([r["target"] for r in train]),dtype=torch.float32)
    for _ in range(50):
        opt.zero_grad()
        loss = (model(x,mask)-y).square().mean()
        loss.backward()
        opt.step()
    model.eval()
    with torch.no_grad():
        prediction = model(*padded([r["seq"] for r in test])).numpy()
    torch.save(model.state_dict(),out/f"transformer-{h}.pt")
    scores["transformer"] = [dict(id=row["id"],km=float(np.linalg.norm(p-row["target"])*R/1000))
                             for row,p in zip(test,prediction)]
    residual = [row for row in train if row["features"] is not None]
    scores["boosted_train"] = len(residual)
    candidates = [row for row in test if row["features"] is not None]
    if len(residual)<2 or not candidates:
        return scores
    features = np.stack([row["features"] for row in residual])
    targets = np.stack([row["target"]-row["fixed"] for row in residual])
    estimators = []
    for j in range(3):
        learner = GradientBoostingRegressor(n_estimators=30,max_depth=1,random_state=seed)
        estimators.append(learner.fit(features,targets[:,j]))
    joblib.dump(estimators,out/f"boosted-residual-{h}.joblib")
    features = np.stack([row["features"] for row in candidates])
    offsets = np.column_stack([model.predict(features) for model in estimators])
    scores["boosted_residual"] = [dict(id=row["id"],
         km=float(np.linalg.norm(row["fixed"]+offset-row["target"])*R/1000))
         for row,offset in zip(candidates,offsets)]
    return scores


def main():
    torch.set_num_threads(1)
    p = Path("results/pilot/cosmos1408/seed0")
    out = p/"sequence-comparators"
    cfg = json.loads((p/"fixed/manifest.json").read_text())
    if set(cfg["test"]) & set(cfg["train"]):
        raise ValueError("Pilot train and test IDs overlap")
    weather = {int(k):v for k,v in json.loads((CLEAN/"weather.json").read_text()).items()}
    train = collect(cfg["train"],out/"training-fixed","train",cfg,weather)
    test = collect(cfg["test"],p/"fixed/persistence","test",cfg,weather)
    rows = {}
    for h in HORIZONS:
        rows[h] = fit_models(train[h],test[h],h,out,cfg["seed"])
        atomic(out/f"summary-{h}.json",rows[h])
    atomic(out/"summary.json",rows)
    print(json.dumps(rows))


if __name__ == "__main__":
    main()
