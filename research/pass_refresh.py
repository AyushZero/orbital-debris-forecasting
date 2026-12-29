"""Research GP screen with explicit observation cutoffs and coverage ledger."""
from sgp4.api import Satrec,WGS72
import numpy as np
from orbital_lab.conjunction import screen


def refreshed_screen(histories,cutoff,clock,radius,*,epoch_proxy=False):
    """Use (TLE pair, receipt UTC seconds) records keyed by NORAD ID.

    UTC clock and cutoff in Unix seconds, radius in km. Missing receipt times
    require an explicit historical proxy. Missing objects are never 'clear'.
    """
    clock=np.asarray(clock,dtype=float)
    if (clock.ndim!=1 or len(clock)<2 or not np.isfinite(clock).all() or
        not np.all(np.diff(clock)>0) or not np.isfinite(cutoff) or cutoff>=clock[0] or
        not np.isfinite(radius) or radius<=0):
        raise ValueError('Invalid forecast window')
    jd,sec=np.divmod(clock,86400.)
    ledger={}
    states=[]
    ids=[]
    for key,records in histories.items():
        options={}
        for pair,receipt in records:
            if receipt is None and not epoch_proxy:
                raise ValueError('Missing receipt time')
            if receipt is not None:
                if not np.isfinite(receipt):
                    raise ValueError('Invalid receipt time')
                if receipt>cutoff:
                    continue
            sat=Satrec.twoline2rv(*pair,WGS72)
            if sat.satnum!=int(key) or pair[0][2:7]!=pair[1][2:7]:
                raise ValueError('Mismatched GP identity')
            epoch=(sat.jdsatepoch-2440587.5+sat.jdsatepochF)*86400
            if epoch<=cutoff:
                options.setdefault(epoch,{})[tuple(pair)]=sat
        if not options:
            ledger[key]={'status':'unavailable'}
            continue
        last=max(options)
        if len(options[last])!=1:
            ledger[key]={'status':'conflicting_epoch'}
            continue
        sat=next(iter(options[last].values()))
        status,p,v=sat.sgp4_array(jd+2440587.5,sec/86400.)
        y=np.column_stack([p,v])
        if status.any() or not np.isfinite(y).all():
            ledger[key]={'status':'invalid_arc'}
            continue
        ids.append(key)
        states.append(y)
        ledger[key]={'status':'screened','age_at_start_s':float(clock[0]-last)}
    y=np.stack(states,axis=1) if states else np.empty((len(clock),0,6))
    hits=screen(y,clock-clock[0],radius) if len(ids)>1 else []
    for a in hits:
        a['pair']=(ids[a['i']],ids[a['j']])
        a['utc_s']=float(clock[0]+a['t'])
    return dict(ledger=ledger,ids=ids,states=y,alerts=hits,epoch_proxy=epoch_proxy)
