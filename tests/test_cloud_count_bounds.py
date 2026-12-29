from itertools import product
import pytest
from research.cloud_count_bounds import bounds


def test_attainable_bounds_on_unknown_status():
    for hits, false, predicted_unknown in product(range(3),range(3),range(5)):
        crossed=hits+false+predicted_unknown
        r=bounds(8,2,2,4,crossed,hits,false)
        surplus=[]
        wrong=[]
        for xs in product((0,1),repeat=4):
            surplus.append(2+sum(xs)-crossed)
            wrong.append(2-hits+false+sum(x!=(j<predicted_unknown) for j,x in enumerate(xs)))
        assert min(surplus)==r['surplus_min'] and max(surplus)==r['surplus_max']
        assert min(map(abs,surplus))==r['min_abs_count_error']
        assert max(map(abs,surplus))==r['max_abs_count_error']
        assert min(wrong)==r['wrong_min'] and max(wrong)==r['wrong_max']


def test_impossible_counts():
    with pytest.raises(ValueError):
        bounds(8,2,2,4,8,1,1)
