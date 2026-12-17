import numpy as np
import pytest
from research.confirm_blend import apply
from research.confirm_eval import ranking
from research.confirm_report import simple_gate
from research.confirm_inventory import seal


def test_blend_ties_ignore_input_order_and_outcome():
    rows=[dict(id=str(k),abs_bstar=3.,frozen=x,sgp4=100*k) for k,x in [(3,2),(1,2),(2,4)]]
    apply(rows)
    assert [r["blend_rank"] for r in rows]==[3,2,1]
    assert rows[0]["blend"]==rows[1]["blend"]
    for r in rows:
        r["sgp4"]=0
    apply(rows[::-1])
    assert [r["blend_rank"] for r in rows]==[3,2,1]


def test_missing_outcomes_use_slots_and_ceiling():
    rows=[dict(id=str(i),a_rank=i+1) for i in range(11)]
    scores=[dict(id=str(i),sgp4=11-i) for i in range(1,11)]
    result,=ranking(rows,scores,60,["a"])
    assert result["slots"]==2 and result["unknown"]==1
    assert result["large"]==result["hits"]==1
    assert result["expected"]==pytest.approx(2/11)


def test_no_ml_gate_does_not_use_learned_errors():
    history=[dict(sgp4=20.,smooth=16.,consensus=18.,enhanced=0.) for _ in range(20)]
    assert simple_gate(history[:19])=="sgp4"
    assert simple_gate(history)=="smooth"
    for row in history[:5]:
        row["smooth"]=22
    assert simple_gate(history)=="consensus"


def test_seal_rejects_changed_source(tmp_path):
    p=tmp_path/"stamp.json"
    seal(p,dict(seed=1))
    with pytest.raises(ValueError):
        seal(p,dict(seed=2))
    seal(p,dict(seed=1))

