import numpy as np
from research.risk_study import FIELDS,event,threshold
from research.transfer_score import ALL,summarize
from research.catalogue_reference import label
from debris.prepare import DAY


def row(t,risk):
    return dict({k:"1" for k in FIELDS},event_id="42",mission_id="3",time_to_tca=str(t),risk=str(risk))


def test_message_cutoff_and_post_event_exclusion():
    msgs=[row(5,-12),row(2,-8),row(1.2,-4),row(.5,-6),row(-.2,-20)]
    _,_,x,y=event(msgs)
    assert x[0]==-8 and x[-2:]==[2,4] and y==-6
    assert event([row(1.99,-4),row(.9,-5)]) is None
    assert event([row(2,-6),row(1,-7)]) is None
    msgs[2]=row(1.2,-16)
    assert event(msgs)[2]==x


def test_f2_cutoff_on_training_scores():
    assert threshold(np.array([0,0,1,1]),np.array([.1,.4,.5,.8]))==.5


def test_transfer_summary_tracks_failures_and_window():
    a=dict(days=30,window_cut=0,**{k+"_km":10. for k in ALL})
    b=dict(a,window_cut=1,encoder_km=8.)
    c=dict(a,fixed_km=11.)
    del c["joint_km"]
    report={(r["days"],r["scope"],r["model"]):r for r in summarize([a,b,c])}
    assert report[30,"all","joint"]["failed"]==1
    assert report[30,"all","encoder"]["matched"]==2
    assert report[30,"all","encoder"]["median_km"]==9.
    assert report[30,"complete_window","encoder"]["matched"]==1
    assert report[7,"all","fixed"]["eligible"]==0


def test_alignment_to_first_label_in_tie():
    x=np.array([0,6.5,7.5,29,31])[:,None]*DAY
    assert label(x,0,7)==1
    assert label(x,0,30)==3
    assert label(x[:3],0,30) is None
