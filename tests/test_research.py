import numpy as np
import pytest
from research.catalogue_reference import label, error_metrics, stats
from research.extension import select, paired_summary
from research.domain_audit import classify
from debris.prepare import DAY


def test_nearest_label_and_cutoff():
    x = np.zeros((4,8))
    x[:,0] = np.array([0.,29.,31.,89.])*DAY
    assert label(x,0,30) == 1
    assert label(x,0,90) == 3
    assert label(x,0,180) is None
    assert label(x,0,1) is None


def test_metric_and_outcome_accounting():
    y = np.array([7e6,0.,0.,0.,7600.,0.])
    x = np.array([0.,7e6,0.,0.,0.,0.])
    observed = error_metrics(x,y)
    assert observed["phase_deg"] == pytest.approx(90.)
    assert observed["radius_delta_km"] == 0
    assert classify(7000,3000) == "prediction_outside"
    assert classify(7000,7000) == "inside"
    counts = stats([dict(status="ok",window_cut=0,**observed),
                    dict(status="sgp4_6"),dict(status="missing"),dict(status="short_prefix")])
    assert (counts["eligible"],counts["failures"],counts["scored"]) == (3,1,1)
    with pytest.raises(ValueError):
        stats([dict(status="pending")])


def test_frozen_extension_membership_and_pairing():
    index = {"1":"a","2":"a","3":"a","4":"b"}
    assert set(select(index,"a",{"1"},2)) == {"2","3"}
    assert select(index,"a",{"1"},2) == select(dict(reversed(list(index.items()))),"a",{"1"},2)
    data = [dict(status="paired",fixed_error_km=a,density_error_km=b)
            for a,b in [(10,1),(2,4),(6,5)]]
    results = paired_summary(data+[dict(status="failed_density")])
    assert results["wins"]==2
    assert results["median_paired_delta_km"]==-1
    assert results["counts"]["failed_density"]==1
    assert results["fixed_median_km"]==6
    assert results["density_median_km"]==4
