"""Paired audit of H20 interventions, retaining every trigger."""
from research.h18 import load, save_csv, col, read, digest, metrics, Path
from research.h20_stress import DEST
ROOT = Path("results/h21-v1")

def main():
    ROOT.mkdir(exist_ok=True)
    hashes = read(DEST/"complete.json")["tables"]
    output = []
    for p in sorted(DEST.glob("H*.csv")):
        assert digest(p)==hashes[p.name]
        rows = load(p)
        for day in sorted(set(col(rows,"day"))):
            batch = [r for r in rows if int(r["day"])==day]
            y,s,x = [col(batch,k) for k in ("error","solar95","peak95")]
            if (x>s).any():
                output.append(dict(source=p.stem,day=int(day),n=len(y),factor=x[0]/s[0],
                    recovered=sum((y>s)&(y<=x)),delta_loss=metrics(y,x)["loss"]-metrics(y,s)["loss"]))
    save_csv(ROOT/"audit.csv",output)

if __name__=="__main__":
    main()
