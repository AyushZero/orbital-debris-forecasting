# Reproduce the paired development comparison

Use Python 3.11 in the repository root with the research dependencies installed.

~~~sh
python -m pip install -r requirements-research.txt
python -m research.replay_attribution
python -m pytest -q tests
~~~

The replay recomputes the six pooled and 42 subgroup summaries from 16,102 paired development errors in km, including the stratified intervals. Each row represents one object at one horizon on one panel. Identifiers and orbital elements are omitted. The five shared and five regression states per training fold are JSON with feature normalization. Both 2009 populations share a fold.

R1–R5 tables preserve selected diagnostics for propagation, phase, survival, synthetic recovery and uncertainty. The frozen R6.1 aggregate preserves the failed 30-day gate, descriptive 90-day result and unavailable 180-day result. Do not run validation readers or unlock other events. Full retraining and three archive-dependent R6 tests require separate authorized inputs. This replay checks the statistical comparison from stored errors.

Satellite catalogue attribution and data boundaries are in the [project README](../../README.md).

