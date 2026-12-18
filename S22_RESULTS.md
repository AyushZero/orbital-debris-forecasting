# S22 | Final propagation comparison on reserved CZ-6A fragments

**The S20 historical selector failed the frozen improvement criteria.** On 91 matched 30-day endpoints it reduced the median catalogue discrepancy by 62.33 km relative to coupled physics. The 95% interval included zero and the mean increased by 60.66 km. The S13 neural model also transferred poorly. Close propagation experiments here and retain all three findings in the paper.

## What was held out

The August 2024 CZ-6A event occurred after Fengyun training and the 2009 development collision. S07 through S09 had studied other fragments of this event. S07 also generated a coverage inventory for the archive. This comparison tests additional model evaluation IDs from a familiar event. It cannot establish generalization to an entirely new event or accuracy against independent tracking.

Before target matching, we rebuilt the prior exclusions from the earlier manifests, S08 panels and S09 selections, verified agreement with S10 and added the 44 S15 training additions. We checked the resulting S15 union against the S12 split, S20 comparisons and S21 cases. We checked H-series membership CSVs for overlap without running calibration. Of 664 available tracks, 240 belonged to prior panels and none overlapped those H membership files. Of 424 remaining, 358 satisfied the prefix and possible follow-up criteria. The [protocol](S22_PROTOCOL.md) selected 96 by salted SHA-256 rank without replacement. All 96 are now excluded from future validation.

Starting perigees ranged from 514.25 to 802.68 km. None supported the below-445 km check. Four fits failed the phase guard and one was too sparse. All methods used the common fallback on these starts. The selector chose wide 55 times and coupled 41 times including fallbacks.

## Chronology and reproducibility

Both S13 checkpoints reproduced their saved corrections on all 41 Fengyun training prefixes. The 35 contributing histories supplied 61 short labels ending in June 2007. Normalization used only the 41 source prefixes, ending in October 2007. Target features used orbital elements from the prefix only and completed-day weather. We averaged seed-specific physical corrections, then used the existing guard. S20 refit each historical model from its prefix. No network or threshold was trained on the new IDs.

We locked IDs, then all physical choices, then nearest eligible timestamps. We sealed the 692 propagated states before reading reference positions for scoring. The timestamp tolerances were half a day at day 7 and one day at day 30. Each forecast used actual elapsed time, 60 s integration and persistent weather. There were 78 fragments matched at both horizons, four only at day 7, 13 only at day 30 and one at neither. No replacements, endpoint imputation or inferred reentries. No matched forecast left the model domain. Missing targets can still bias the comparison.

## Position discrepancies

All distances are 3D km relative to later catalogue fits. Extreme counts include completed forecasts above 10,000 km. The fallback subset had four matches at each horizon with medians 1,228.43 and 1,099.55 km.

| Day | Method | Matched | Median | Mean | p90 | Extreme |
|---|---|---:|---:|---:|---:|---:|
| 7 | Coupled | 82 | 59.09 | 193.10 | 367.12 | 0 |
| 7 | Wide | 82 | 53.57 | 176.24 | 329.55 | 0 |
| 7 | Selected | 82 | 53.51 | 176.24 | 329.55 | 0 |
| 7 | Guarded S13 | 82 | 111.96 | 254.44 | 581.92 | 0 |
| 30 | Coupled | 91 | 1,087.67 | 2,511.10 | 8,094.58 | 5 |
| 30 | Wide | 91 | 1,023.52 | 2,569.60 | 8,066.88 | 5 |
| 30 | Selected | 91 | 1,025.34 | 2,571.76 | 8,094.58 | 5 |
| 30 | Guarded S13 | 91 | 2,266.26 | 3,503.70 | 8,679.76 | 8 |

The primary selected minus coupled difference in medians was −62.33 km [−334.07, +9.81]. Of 91 comparisons, 22 improved, 39 tied and 30 worsened. The paired percentile interval used 10,000 object resamples, seed 2222. It conditions on available endpoints within a single event and cannot quantify event-level uncertainty. The seven-day difference was −5.59 km [−18.90, +0.78]. Secondary day-30 contrasts were −64.14 km [−335.87, +9.81] for wide minus coupled and +1,178.60 km [+616.32, +1,990.67] for S13 minus coupled. Secondary contrasts have no multiplicity adjustment.

## Failure review and stopping decision

Fragment 60698 improved on the inner check from 14.08 to 9.05 km. The wide refit reached all three bounds, with phase shift −3 km, semilatus rectum shift +60 m and drag multiplier 5. The day-30 discrepancy increased from 4,264.68 to 9,789.69 km. Its +5,525.00 km change accounts for almost the entire +5,519.72 km sum of paired changes. The remaining 90 changes sum to −5.28 km. We retained every case. Fragment 60853 provided the largest improvement, from 8,684.71 to 6,903.57 km. The five selected extremes were 61427, 61374, 61348, 61098 and 61484. Only 61374 used fallback.

S20's positive development result did not establish repeatable improvement here. Keep coupled physics as a reference. Report the selector and neural models as evaluated alternatives. No further propagation tuning, encoder integration or additional transfer panel in this project cycle.

## Reproduction

With local archives and prior receipts retained, use PYTHONPATH=.deps and OMP_NUM_THREADS=1. Run in order.

~~~text
python -m research.s22_lock
python -m research.s22_fit
python -m research.s22_forecast
python -m research.s22_report
python -m pytest -q
~~~

Under results/s22-v1, lock-v2 holds the active audit, IDs and blocked.json. The first lock directory retains a pre-selection JSON integer serialization failure. Fit stores prefix features, physical estimates and choices.json. Forecast contains timestamps and per-object state checkpoints. Report contains coverage, individual RTN errors, paired contrasts, changes, summary and decision.json. Preserve the sealed data and do not reuse these objects as unseen.
