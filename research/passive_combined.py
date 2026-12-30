"""Combined 2023 CRD1 and CRD2 pass analysis. Preserve partial-coverage pilot."""
from pathlib import Path
from research import passive_observations,passive_reference,passive_predict,passive_score

OBS=Path('results/passive-observations-v2')
REF=Path('results/passive-reference-v2')
PRED=Path('results/passive-predict-v2')
SCORE=Path('results/passive-score-v2')


def run(pilot=False):
    assert len(list(passive_observations.RAW.glob('*.np2')))==40
    obs,ref,pred,score=[p if pilot else Path(str(p).replace('-v2','-v3')) for p in (OBS,REF,PRED,SCORE)]
    passive_observations.run(obs,True,not pilot)
    passive_reference.run(ref,obs)
    passive_predict.run(pred,obs,ref)
    passive_score.run(score,pred,obs,ref)


if __name__=='__main__':
    import sys
    run('--pilot' in sys.argv)
