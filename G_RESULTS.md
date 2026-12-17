# G01–G02 | Wider drag search and matched encoder comparison

The full encoder reduced the mean of three cloud medians by 22.5% versus the training-cost scalar and 8.9% versus the alternative scalar selected by median error. SGP4 still had substantially lower position discrepancies.

## Held-out objects

We retained 240 fit objects and 48 previously seen validation objects. For each cloud we reserved the next 24 eligible objects in the original hash order. These IDs were unseen by this encoder fit. The clouds and broader catalogue results were already familiar, so the comparison measures within-cloud transfer. The [protocol](G_PROTOCOL.md) fixes the two architectures, budgets, five seeds, selection and primary comparison.

| Method | Fengyun km | Iridium km | Cosmos 2251 km | Mean of medians km |
|---|---:|---:|---:|---:|
| Prefix prior | 247.8 | 546.4 | 261.5 | 351.9 |
| Training-cost scalar 4× | 159.5 | 408.2 | 215.0 | 260.9 |
| Alternative scalar 8× | 209.7 | 267.7 | 188.5 | 222.0 |
| Context only | 106.3 | 339.4 | 181.0 | 208.9 |
| Context and time-tagged observations | 106.3 | 339.4 | 161.1 | 202.2 |
| SGP4 | 59.8 | 173.9 | 44.4 | 92.7 |

The full selector improved 28 objects, tied 39 and worsened five versus 4×. Its median gain over context alone arose in Cosmos 2251. The full model's individual seeds ranged from 179.8 to 211.7 km, compared with 201.3–212.5 km for context only. This variation limits claims about the additional value of the observation sequence. Both models used a time-tagged set architecture. The context control retained summary statistics from the same prefix. The reserved propagation runs had no failures. See [all seeds](results/g-v1/summary.csv) and [per-object changes](results/g-v1/individual.csv).

The penalized training objective selected 4×. A subsequent training-only selection by the reported mean of medians favored 8×, which beat the full model on Iridium. The implementation clipped areas at 0.2 m²/kg. For 286 of 288 fit and validation objects this made 16× and 32× identical. The upper search therefore has little resolving power. See [training scores](results/g-v1/training.csv) and [alternative control](results/g-v1/sensitivity/complete.json).

## E06 | Independent area-to-mass reference

We used the published ratios of 0.00531, 0.00537 and 0.00531 m²/kg for NORAD 12388, 14483 and 23278, respectively. We assumed these ratios remained applicable in 2025. The reference study used a more detailed drag-coefficient model. Our approximation fixes the coefficient at 2.2. [Mutschler et al., Table 1](https://doi.org/10.1029/2025AV002079)

We divided the first 360 days of 2025 into twelve 30-day intervals, requiring at least ten observations spanning 25 days. The first two satellites supplied the mean ratio of observed semimajor-axis loss to loss modeled from their published areas. We applied that common factor to the third satellite's modeled loss. The median factor was 0.680. Median absolute discrepancy fell from 334 to 70 metres. This is a simultaneous reconstruction with observed orbital elements throughout each interval. [Held-out intervals](results/g-anchor-v1/heldout.csv)

Delaying the scale by one interval reduced the median discrepancy from 331 to 236 metres across the eleven available comparisons and improved six. Even this check uses the target interval's orbit and weather to compute exposure. It evaluates the stability of a scale estimate. A prospective forecast needs a separate test. The estimate can absorb drag-coefficient error, orbital sampling and catalogue fit effects. Independent density validation for the debris clouds and a calibrated size-dependent NASA prior remain open. The local SATCAT radar categories do not supply measured characteristic lengths. [Lagged check](results/g-anchor-v1/lagged.csv)

## Reproduction

Use the existing project environment, PYTHONPATH=.deps and one OMP and OpenBLAS thread. Run the following from the project root in order. Each trainer saves every ten epochs and the trajectory routines reuse completed objects.

~~~powershell
python -m research.g_anchor
python -m research.g_grid
python -m research.g_fit
python -m research.g_audit
python -m research.g_sensitivity
~~~
