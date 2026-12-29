"""Supplemental, explicitly stale GP reviews. Never substitute into matched scores."""
import numpy as np
from research.pass_refresh import refreshed_screen


def supplemental(histories,cutoff,clock,radius,*,epoch_proxy=False,max_age_h=48):
    """Cap epoch age at cutoff. Return separate review queue and unsupported IDs."""
    if not np.isfinite(max_age_h) or max_age_h<=24:
        raise ValueError('Require a finite supplemental cap above 24 h')
    result=refreshed_screen(histories,cutoff,clock,radius,epoch_proxy=epoch_proxy)
    for key in result['ids']:
        row=result['ledger'][key]
        hours=(row['age_at_start_s']-(clock[0]-cutoff))/3600
        row['age_h']=hours
        if hours>max_age_h:
            row['status']='expired'
        elif hours>24:
            row['status']='stale_review'
    alerts=[]
    for hit in result['alerts']:
        states={result['ledger'][key]['status'] for key in hit['pair']}
        if 'expired' not in states and 'stale_review' in states:
            alerts.append(hit)
    return dict(ledger=result['ledger'],reviews=alerts,epoch_proxy=epoch_proxy)
