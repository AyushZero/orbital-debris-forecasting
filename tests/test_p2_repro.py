import numpy as np
import pytest
from research.p2_sensitivity import partition
from research.p2_compare import compare_file
from research.p2_reproduce import rerun

def test_phase_subgrids_cover_all():
    parts=[partition(i) for i in range(4)]
    for p in parts:
        np.testing.assert_array_equal(p//4,np.arange(48))
        np.testing.assert_array_equal(np.bincount(p%4),[12]*4)
    np.testing.assert_array_equal(np.sort(np.concatenate(parts)),np.arange(192))

def test_refuse_overwrite(tmp_path):
    with pytest.raises(FileExistsError):rerun(tmp_path)

def test_compare_data_not_container(tmp_path):
    a=tmp_path/'a.npz'
    b=tmp_path/'b.npz'
    x=np.array([np.nan,2.])
    np.savez(a,x=x)
    np.savez_compressed(b,x=x)
    compare_file(a,b)
    np.savez(b,x=x+.0001)
    with pytest.raises(AssertionError):compare_file(a,b)
