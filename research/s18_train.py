"""S18 paired training using the sealed S17 training loop."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch

import torch
from research import s17_train as base
from research.s17_train import o

ROOT = Path("results/s18-v1")
FIT = ROOT/"fit"
SEEDS = tuple(range(14,20))
CELLS = tuple(p+a for p in "ML" for a in "BCS")
JOBS = [(c,k) for k in SEEDS for c in CELLS]
original = base.contributions


def scale_only(costs, net, clip=False):
    _, norms, _, cosine, capped = original(costs, net, True)
    loss = torch.stack(costs).mean()
    raw = torch.cat([g.flatten() for g in torch.autograd.grad(
        loss, tuple(net.parameters()), retain_graph=True)])
    source, target = raw.norm(), capped.norm()
    if source == 0 and target > 0:
        raise ArithmeticError("Undefined batch direction")
    ratio = target/source if source > 0 else torch.ones_like(source)
    adjusted = raw*ratio
    torch.testing.assert_close(adjusted.norm(), target)
    return loss*ratio, norms, ratio.expand_as(norms), cosine, adjusted


def train(job):
    fn = scale_only if job[0].endswith("S") else original
    with patch.multiple(base, FIT=FIT, contributions=fn):
        return base.train(job)


def seal(path, files):
    if path.exists():
        o.g.verify(path)
    else:
        o.receipt(path, files)


def main():
    FIT.mkdir(parents=True, exist_ok=True)
    paths = [base.FIT/"inputs.json", base.EXTRA/"locked.json"]
    for p in paths:
        o.g.verify(p)
    seal(FIT/"inputs.json", paths+[Path(__file__), Path("S18_PROTOCOL.md"),
         *[Path("research")/f"s{i}_train.py" for i in (12,13,15,16,17)],
         Path("research/s12_model.py")])
    with ProcessPoolExecutor(6) as pool:
        histories = list(pool.map(train, JOBS))
    o.save_csv(FIT/"history.csv", sum(histories, []))
    seal(FIT/"complete.json", [FIT/"inputs.json", FIT/"history.csv",
         *[FIT/c/f"short-joint-{s}/complete.json" for c,s in JOBS]])
    o.log("S18a1 all 36 final models frozen.")


if __name__ == "__main__":
    main()
