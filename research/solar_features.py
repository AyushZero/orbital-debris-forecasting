"""Generate exactly the same daily MSIS profiles once per unique day."""
from research import transfer_fit as tf
from research.transfer_fit import np,ROOT,read,DEST,DAY,torch,lock
from pathlib import Path
from functools import lru_cache
from research.aligned_fit import features
original_atm=tf.atm


@lru_cache(None)
def daily(block):
    return original_atm(block*15+15)


def cached_atm(day):
    # Cache independently of any learned quantities.
    alt=daily((day-15)//15)[0]
    rho=np.stack([daily(i//15)[1][i%15] for i in range(day-15,day)])
    return alt,rho


def process(src,dst):
    if not dst.exists():
        from unittest.mock import patch
        with patch.object(tf,"atm",cached_atm):
            rows=[tf.augment(r) for r in read(src) if r["p"] is not None and r["status"]=="ok"]
        lock(dst,rows)
    return read(dst)


if __name__=="__main__":
    a=process(DEST/"train.json",ROOT/"encoded.json")
    source=[r for r in read(DEST/"train.json") if r["p"] and r["status"]=="ok"]
    for r,raw in zip(a[::1300],source[::1300]):
        assert np.allclose(r["x"],tf.augment(raw)["x"],atol=1e-9,rtol=1e-9)
    print(len(a))
