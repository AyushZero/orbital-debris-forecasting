"""Post hoc phase decomposition and paired fragment intervals, not event intervals."""
import numpy as np
from research.cloud_audit import read
from research.cloud_panel import OUT,save_csv


def nonphase(p,q,v):
    # Minimum distance to the reference circle at fixed radius in its orbital plane.
    normal = np.cross(q,v)
    normal /= np.linalg.norm(normal,axis=1)[:,None]
    z = (p*normal).sum(1)
    projected = np.linalg.norm(p-z[:,None]*normal,axis=1)
    return np.hypot(z,projected-np.linalg.norm(q,axis=1))


def main():
    rng = np.random.default_rng(20261222)
    rows = read(OUT/"original_scores.csv")
    result = []
    for h in (30,90,180):
        a = [r for r in rows if int(r["h"])==h]
        archive = np.load(OUT/f"original_{h}d.npz")
        assert archive["ids"].tolist()==[r["id"] for r in a]
        q = archive["reference"]
        labels = np.array([r["cloud"] for r in a])
        names = ["sgp4","trend","median_star","checked","transfer","msis"]
        errors = np.array([[float(r[k]) for k in names] for r in a])
        for cloud in ["all","fengyun","both2009","cosmos1408"]:
            parents = (sorted(set(labels)) if cloud=="all" else
                       ["iridium","cosmos2251"] if cloud=="both2009" else [cloud])
            groups = [np.where(labels==p)[0] for p in parents]
            idx = np.concatenate(groups)
            draws = []
            for _ in range(20):
                sample = np.column_stack([rng.choice(g,(100,len(g))) for g in groups])
                m = np.median(errors[sample],axis=1)
                draws.append(m-m[:,:1])
            low,high = np.percentile(np.vstack(draws),[2.5,97.5],axis=0)
            for j,name in enumerate(names):
                pred = archive[name]
                valid = idx[pred[idx,6]==1]
                residual = nonphase(pred[valid,:3],q[valid,:3],q[valid,3:])
                result.append(dict(h=h,cloud=cloud,model=name,n=len(idx),valid=len(valid),
                    median=np.median(errors[idx,j]),valid_median=np.median(errors[valid,j]),
                    phase_removed_median=np.median(residual),
                    delta=np.median(errors[idx,j])-np.median(errors[idx,0]),
                    low=low[j],high=high[j]))
    save_csv(OUT/"diagnostics.csv",result)


if __name__=="__main__":
    main()
