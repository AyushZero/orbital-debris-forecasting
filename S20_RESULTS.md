# S20 | Estimating drag separately from solar pressure

**Advance the historical selector to further development.** It passed the [prespecified comparison](S20_PROTOCOL.md) against coupled physics on the reused 2009 collision sample. Evidence against guarded S13 at day 30 remains inconclusive. Keep S13 as the neural comparator. No independent labels were opened and no network was retrained.

## Historical validation

For each fragment, we forecast the final catalogue epoch of its existing 14-day prefix from the last observation at least two days earlier. To choose between coupled and wide, we repeated the split inside the retained history. A strictly better successful wide forecast at this inner endpoint allowed the wide fit at the outer cutoff. Sparse or rejected outer fits retained the raw forecast. The fit and selection stages used only information available by their respective cutoffs. We used persistence of completed-day weather for forecasts. A second experiment refitted from the full prefix and forecast the existing 30-day match. Consequently the first target became historical information for the second experiment. These are related comparisons.

All fits use one regularized linear update to along-track residuals, with 2 km residual scale and priors of 1 km and 20 m on phase displacement and semilatus rectum. Coupled changes area for both drag and solar pressure. Matched changes drag alone with the same 0.1–2.5 multiplier bounds and prior SD 0.5. Extended lifts the upper bound to 5. Wide also increases prior SD to 2. These three fix the solar area at 0.08 m²/kg. The selector retains coupled when wide is unsupported or fails its inner comparison. Multipliers describe effective acceleration and do not establish true area, density or mass.

### Median 3D catalogue discrepancy in km

| Method | Fengyun tail (85) | Collision tail (105) | Collision day 30 (105) |
|---|---:|---:|---:|
| Raw | 28.98 | 17.53 | 450.34 |
| State only | 17.77 | 13.57 | 373.89 |
| Coupled physics | 12.02 | 8.66 | 228.64 |
| Matched | 12.22 | 8.34 | 230.12 |
| Extended | 13.48 | 5.04 | 150.49 |
| Wide | 13.48 | 4.10 | 137.32 |
| Selected, primary | 12.15 | 5.01 | 144.69 |
| Guarded S13 | — | — | 176.77 |

The collision tail spanned 2.00–11.96 days (median 2.45). The **primary difference in pooled medians was −3.64 km [−5.80, −0.44]**, a 42.1% reduction. There were 51 improvements, 45 ties and nine regressions. Mean fell from 45.48 to 43.04 km, p90 from 75.43 to 68.89 km, with zero failures. Cosmos 2251 medians fell from 7.21 to 5.32 km and Iridium from 10.30 to 3.68 km. Intervals are 95% paired within-parent percentile intervals from 10,000 draws with seed 2020. They condition on the observed fragments. Both parents belong to one repeatedly studied collision. Secondary comparisons lack multiplicity adjustment.

The Fengyun result went the other way (+0.13 km [−3.05, +0.13]). Of 85 histories, 72 supported the outer fit, 69 supported inner estimation and 35 chose wide. Five sparse histories, seven phase rejections and one domain rejection retained raw forecasts. All methods incurred three 20,000 km penalties on 29716, 30457 and 31454. The 22 low-perigee histories had unchanged median 91.30 km. This limits claims about transfer and low-altitude robustness.

## Day-30 tail checks

| Method | Mean km | p90 km | Failures | Successful errors above 10,000 km |
|---|---:|---:|---:|---:|
| Coupled | 1,303.45 | 3,288.21 | 1 | 4 |
| Selected | 1,143.19 | 2,565.25 | 1 | 3 |
| Wide | 1,124.16 | 2,420.92 | 1 | 3 |
| S13 | 1,242.83 | 2,607.48 | 1 | 4 |

Selected minus coupled was −83.95 km [−201.80, −1.38] with 45 improvements, 46 ties and 14 regressions. Selected minus S13 was −32.08 km [−146.25, +28.19]. All methods retained the 34444 domain penalty. The largest gain versus coupled was 34612 (10,462.42 to 1,542.00 km). Its wide estimate reached both negative state bounds with drag multiplier 4.24. The worst regression was 34105 (89.90 to 461.99 km). Its inner forecast improved from 14.87 to 1.94 km but its refit used a multiplier of 4.97. Short-term ranking can mislead at longer horizons. Fragments 34514, 34768 and 35490 remained above 10,000 km.

**Post hoc sensitivity.** Omitting 34612 still yielded a 69.16 km median and 76.03 km mean reduction versus coupled. Across all single omissions the day-30 median reduction ranged from 67.13 to 85.21 km. The primary tail reduction ranged from 3.34 to 3.77 km. All 202 usable inner distances at full-prefix selection exactly matched the earlier coupled and wide forecasts. No omission entered the primary estimates.

Wide alone had lower pooled medians on both collision panels. Selected minus wide was +0.91 km [−0.41, +1.20] on the historical tail and +7.37 km [−2.93, +56.14] at day 30. The matched comparison changed little. The ablations suggest wider drag bounds explain much of the gain. There is no demonstrated incremental advantage to selection. Retain both for a frozen comparison.

## Identifiability and recovery

The median norm of the drag derivative after projecting out the two state columns was 6.73 km per unit multiplier for valid Fengyun fits and 7.87 km for valid collision tail fits. Three valid fits in each group fell below 2 km. This local diagnostic depends on observation count, geometry and the assumed dynamics. It does not measure calibrated uncertainty. On collision tails, 101 fits were valid and 92 had valid inner fits. Wide was selected 60 times. Drag bound hits declined from 46 coupled to 36 selected. At full prefix 59 chose wide and 36 hit bounds versus 50 coupled.

Synthetic recovery used 36 same-model histories with known multipliers and endpoint perturbations. Mean absolute multiplier errors include fallback cases.

| Perigee | Coupled | Extended | Wide | Selected |
|---|---:|---:|---:|---:|
| 350 km | 0.759 | 0.759 | 0.759 | 0.759 |
| 550 km | 0.390 | 0.032 | 0.023 | 0.025 |
| 800 km | 0.583 | 0.580 | 0.108 | 0.117 |
| All | 0.577 | 0.457 | 0.297 | 0.300 |

All three 350 km cases with multiplier 4 exceeded the historical phase guard. Recovery under ideal dynamics does not validate real parameter identification. Future work should compare wide and selected under a locked design and test robustness to force mismatch before integrating a new physical baseline with the learned encoder.

## Reproduction and checkpoints

With local research dependencies, set PYTHONPATH=.deps and OMP_NUM_THREADS=1. Run these commands in order. Keep the original S10, S12, S15 and S19 artifacts.

~~~text
python -m research.s20_fit source
python -m research.s20_fit synthetic
python -m research.s20_score source
python -m research.s20_fit collision
python -m research.s20_fit full
python -m research.s20_score collision
python -m research.s20_score full
python -m research.s20_report
python -m research.s20_sensitivity
python -m pytest -q
~~~

Under results/s20-v1 each panel has fit/choices.csv and individual checkpoints. Real panels include score/individual.csv. Report tables contain recovery, support, summary, paired, changes and decision.json. The sensitivity folder stores the extra paired comparisons and 525 influence rows. The same commands verify existing checkpoints on restart. All 648 overlapping reference distances reproduced within tolerance.
