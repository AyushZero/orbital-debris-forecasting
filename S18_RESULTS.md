# S18 | Replicating individual gradient clipping

**Keep guarded S13.** Matched individual clipping improved the day-30 median in five of six paired runs. The object interval included zero and the day-30 90th percentile exceeded S13. Both failed the predefined advancement rule. Pause clipping experiments and keep fresh labels locked.

## Catalogue discrepancies

Median 3D distance in km from later catalogue fits. Each new ensemble averages six physical correction vectors before propagation. The historical S13 ensemble remains fixed. Rejected fits use the original physical fallback. We scored 15,876 new forecasts plus 756 reference scores across 378 available object-horizon pairs.

| Guarded method | Day 1 (84) | Day 3 (98) | Day 7 (91) | Day 30 (105) |
|---|---:|---:|---:|---:|
| Coupled physics | 4.50 | 9.79 | 24.86 | 228.64 |
| S13 | 4.09 | 8.62 | 23.68 | 176.77 |
| Matched batch (MB) | 3.90 | 8.02 | 23.07 | 190.49 |
| Matched scale (MS) | 3.86 | 7.91 | 22.50 | 183.98 |
| Matched individual (MC) | 3.58 | 6.87 | 17.57 | 157.95 |
| Low batch (LB) | 4.36 | 9.17 | 24.24 | 217.75 |
| Low scale (LS) | 4.28 | 8.98 | 23.89 | 217.23 |
| Low individual (LC) | 4.24 | 9.18 | 23.80 | 192.13 |

## Two sources of variability

**Objects.** MC minus MB was −32.54 km (17.1% lower median) at day 30. The paired 95% percentile interval was [−97.59, +4.26] km across 10,000 resamples within parent, seed 1818, holding weights fixed. MC improved 71 objects, tied four and worsened 30. Cosmos 2251 medians fell from 149.11 to 123.87 km and Iridium from 358.44 to 337.50 km. These estimates condition on target availability and cannot measure variation across events.

**Seeds.** With fixed objects, MC minus MB day-30 median differences for seeds 14 through 19 were −36.76, +4.30, −39.02, −23.20, −28.88 and −38.43 km. Mean difference was −27.00 km with sample SD 16.54 km. Nonlinear propagation and the median make this different from the ensemble contrast.

**Exploratory contrasts.** Scale alone improved the matched median by 6.51 km [−11.47, +2.48] relative to MB. MC minus MS was −26.03 km [−96.89, +9.92]. Changing direction may contribute, but these intervals leave the mechanism unresolved. LC minus LB was −25.63 km [−29.95, +5.30]. All six MC seed medians beat the fixed S13 median, yet the ensemble difference versus S13 was −18.82 km [−49.89, +11.93]. Secondary intervals have no multiplicity adjustment.

## Failures and decision

MC reduced the day-30 mean from 1,292.78 km for MB to 1,233.29 km versus 1,242.83 km for S13. A few large improvements include 1,934 km on 34336 and 1,205 km on 34288. MC's p90 was 2,625.58 km compared with 3,239.15 for MB and 2,607.48 for S13. All ensemble methods retained one 20,000 km penalty and four successful discrepancies over 10,000 km at day 30. MC's extreme successes were 34612, 34768, 34514 and 35490. Both the failed 34444 and successful 35490 used fallback, so the encoder could not change those forecasts. No earlier ensemble forecast failed.

These are development comparisons against catalogue estimates. Further clipping adjustments on the same event would risk selection bias. Next examine the physical and initial-state contributions to extreme errors on the existing sample before proposing another intervention.

## Design and checks

The [protocol](S18_PROTOCOL.md) selected the matched expansion from the exploratory [S17 result](S17_RESULTS.md). Seeds 14–19 replace the original 12 and 13. Each pair shares initialization and order. We kept the same catalogue objects, so this tests sensitivity to training randomness on a development set. The two collision parents come from a single event.

B applies the existing batch cap. C also caps each fragment's gradient before averaging. S preserves the ordinary batch direction and rescales its norm to that of the C gradient computed at S's current weights. All use AdamW and the final batch cap. The matched norm is local. Momentum and later parameter values can diverge. M denotes matched training histories and L the low-perigee expansion.

Each of 36 models trained for six epochs, with 57 contributing objects and 98 short targets per epoch. All 864 batch records passed checks on order, weighting and epoch receipts. Initial gradient norms agreed across each triplet and initial C and S batch norms matched. The chronology check puts the latest source label before the earliest collision forecast. Collision targets were empty during fitting. The S15 exclusions remain in effect.

Each method and population recorded 72 failed training target evaluations across 3,528 visits to targets. Their penalty stays in the loss. Median cosine between raw and clipped batch gradients at C weights was 0.94 for M and 0.69 for L. Area bounds activated on 175 / 198 / 176 fragment visits for matched B / C / S and 96 / 141 / 93 for low B / C / S out of 2,052 each.

## Reproduction

With the local S15–S17 inputs retained, set PYTHONPATH to .deps and OMP_NUM_THREADS to 1 in PowerShell. Run in order.

~~~text
python -m research.s18_train
python -m research.s18_score
python -m research.s18_report
python -m pytest -q
~~~

The local results/s18-v1/fit directory contains the optimizer states, network weights and fragment traces. The score directory stores locked choices, per-object replays and individual.csv. The report directory contains summary.csv by parent and horizon, paired.csv with object intervals, seeds.csv with individual contrasts, changes.csv, batches.csv and decision.json. Use the same commands to resume an interrupted run with matching input receipts.
