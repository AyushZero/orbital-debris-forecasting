# S10 | Separating initial state and effective drag area

**Retain the one-step coupled estimator.** On 146 training histories, correcting phase, semilatus rectum and effective area together gave a smaller median catalogue discrepancy than correcting either group alone. The second nonlinear update failed the [development rule](S10_PROTOCOL.md). We preserved fresh targets for a different candidate.

## Held prefix tails

All methods started from the same 0.08 m²/kg prior. We used the S09 development split, ending each forecast at the last observation of the original prefix. Horizons ranged from 2.000 to 11.962 days (median 2.480). The fit stopped before the withheld interval. No learned feature from the full history entered the fit. Raw and coupled forecasts reproduced S09. The 60 s solver used completed-day weather with persistence for forecasts. Five sparse histories and two phase rejections reverted to raw, remaining in every comparison. All trajectories completed.

| Method | Median km | p90 km | Difference from coupled median, paired 95% interval km |
|---|---:|---:|---:|
| Raw | 16.197 | 71.18 | +8.665 [5.153, 12.190] |
| State only | 11.745 | 65.03 | +4.213 [2.275, 6.433] |
| Area only | 16.167 | 77.77 | +8.635 [5.105, 13.044] |
| Coupled | 7.532 | 65.65 | Reference |
| Nonlinear check | 7.532 | 65.65 | 0 [0, 0] |
| Refined | 7.527 | 63.12 | −0.005 [−0.048, +0.078] |

The primary comparison used 10,000 paired resamples within clouds, maintaining original cloud sizes and computing pooled medians (seed 1010). Other contrasts are exploratory without multiplicity adjustment. These repeatedly studied training histories share event and weather conditions. Intervals omit event-to-event variation. Later TLE estimates are catalogue references. No independent tracking or 30-day inference follows from these short tails.

The historical objective selected the full linear update over zero and half on every fitted track. Recomputing sensitivities and accepting only lower penalized loss used 834 extra reverse sweeps across 139 fits, ten total per fit including the original four. Refinement won 50 forecasts, tied 48 and lost 48. The largest regression was 94.5 m on 34362 despite a lower historical loss. The worst total miss stayed at 1,402 km. The p90 gain alone did not pass the rule.

Median absolute radial / transverse / normal error was 1.016 / 7.426 / 1.506 km coupled and 1.016 / 7.421 / 1.506 km refined. Median signed phase drift changed from −0.135 to −0.134 mrad/day and median absolute drift from 0.257 to 0.259. Drift uses the wrapped change in projected phase from origin to target. It cannot resolve complete revolutions.

## Known perturbations

Each of 27 synthetic histories uses the same forces for generation and fitting. The three-day target uses those forces too. This favorable design isolates parameter recovery from force mismatch. We varied true area independently of a signed joint phase and semilatus rectum perturbation at the final observation. The two state perturbations were linked.

| Perigee | Coupled → refined median km | Mean absolute area error, m²/kg | Mean absolute semilatus rectum error, m |
|---|---:|---:|---:|
| 350 km | 4.813 → 1.639 | 0.000386 → 0.000021 | 5.00 → 1.11 |
| 550 km | 1.265 → 1.288 | 0.001313 → 0.001035 | 1.25 → 1.22 |
| 800 km | 1.139 → 1.154 | 0.012964 → 0.013222 | 1.67 → 1.68 |

Across controls, median / p90 fell from 1.563 / 6.227 to 1.269 / 1.922 km. The advantage concentrated at 350 km. At 800 km the smallest coupled position median coexisted with the largest area error. Position agreement alone gives insufficient evidence of physical recovery.

## Failure analysis

Among the 139 valid designs the median scaled Jacobian condition number was 49.5 (maximum 9,606). Median correlation between the semilatus rectum and relative area columns was 0.963. These diagnostics show similar historical phase signatures. They do not estimate physical parameter uncertainty.

| Active constraints in coupled fit | Histories | Median km | p90 km | Above 100 km |
|---|---:|---:|---:|---:|
| 0 | 64 | 2.30 | 7.58 | 0 |
| 1 | 18 | 5.55 | 16.35 | 0 |
| 2 | 21 | 23.46 | 74.28 | 1 |
| 3 | 36 | 31.67 | 90.67 | 4 |

This post hoc association may reflect cadence, difficult orbits or model mismatch. The largest miss, Iridium 36082, had four observations and a 3.30-day final gap. Its osculating semimajor axis fell 2,052 m at the last observation and rose 1,781 m over the next 4.00 days. All three corrections reached their upper bounds. Along-track discrepancy was 1,396 km. Osculating elements vary with orbital phase. The reversal motivates a historical consistency test without labeling the last observation erroneous. The next three largest misses were two phase rejections (34444, 35490) and one single-observation fallback (35046). No rows were removed.

## Reproduction and reserve

Run python -m for each entry in order using the environment in [TASKS.md](TASKS.md).

~~~text
research.s10_fit synthetic
research.s10_fit dev
research.s10_report
research.s10_audit
~~~

Under results/s10-v1, synthetic and dev contain per-ID estimates and signed scores. Report tables are in report/summary.csv, paired.csv and changes.csv. The audit folder holds bounds.csv, blocked.json and reserve.csv. After excluding prior panels including every S09 selection, existing manifest counts leave 161 Iridium, 825 Cosmos 2251 and 358 CZ-6A candidates under S09 prefix rules. These are familiar events and target coverage remains unknown. No new labels were inspected, no learned weights changed and no candidate advanced.
