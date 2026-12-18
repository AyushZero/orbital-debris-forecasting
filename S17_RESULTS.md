# S17 | Does limiting each fragment’s gradient improve forecasts?

**Per-fragment clipping reduced gradient concentration but failed the [advance criterion](S17_PROTOCOL.md).** On 98 matched collision fragments, day-3 median discrepancy changed from 9.33 to 9.22 km for the low-altitude expansion. The paired difference was −0.11 km [−1.51, +0.78]. Keep the guarded S13 development comparator and coupled physics reference. No fresh evaluation was opened.

## What changed

We replayed the S16 low-perigee (LL) and matched (MM) training populations with their original scaling. Each has 57 scheduled contributors and 98 day-1 or day-3 targets per epoch. Each network used six epochs, seeds 12 or 13 and identical within-population initialization and batch order. LC and MC denote the corresponding interventions.

For each fragment we computed the full network parameter gradient of its mean trajectory loss plus regularization. The intervention multiplies each gradient by the smaller of one and the reciprocal of its norm, then averages without renormalizing. All runs retain the original batch norm cap of one and AdamW. Each batch gradient matched the independently summed parameter gradients. The 24 control checkpoint states and frozen predictions reproduced the previous controls exactly.

## Influence during training

For each batch we measured the largest individual gradient norm divided by the sum of individual norms after any per-object cap. This measures concentration before vector cancellation and optimizer momentum. It cannot determine the effect of an individual observation on the final model.

| Population and method | Median largest share | Maximum share | Object visits clipped | Batches over norm 1 |
|---|---:|---:|---:|---:|
| Low, batch only | 37.5% | 89.1% | 0 / 684 | 45 / 48 |
| Low, individual | 7.1% | 13.2% | 557 / 684 | 0 / 48 |
| Matched, batch only | 17.8% | 34.4% | 0 / 684 | 17 / 48 |
| Matched, individual | 7.6% | 14.6% | 476 / 684 | 0 / 48 |

The cap affected ordinary fragments too. In LC it applied to 249 of 264 high-exposure visits and 308 of 420 ordinary visits. At the same intervention weights, the median cosine between the uncapped and individually capped batch directions was 0.684 for LC and 0.935 for MC. Thus the change affected both scale and direction. The low population’s area clamps increased from 36 to 58 visits. Matched clamps fell from 53 to 49. Each arm still had 24 failed training target evaluations across both seeds, on 29716 and 31454 in the low population and 30457 in the matched population.

## Chronological development scores

Values are median 3D discrepancies in kilometres from later catalogue fits. Both 2009 parents are held out of training but have been studied repeatedly. Parameter averages across seeds enter the propagator. The guard retains the physical fallback on unsuccessful historical fits. There are 378 matched object-horizon pairs across 105 objects. The 6,804 scores include 3,780 reused control scores and 3,024 new forecasts.

| Guarded model | Day 1 (84) | Day 3 (98) | Day 7 (91) | Day 30 (105) |
|---|---:|---:|---:|---:|
| S13 comparator | 4.09 | 8.62 | 23.68 | 176.77 |
| LL | 4.43 | 9.33 | 24.83 | 210.42 |
| LC, prespecified candidate | 4.23 | 9.22 | 23.29 | 190.03 |
| MM | 4.13 | 7.88 | 22.89 | 191.96 |
| MC, exploratory | 3.90 | 7.28 | 19.59 | 162.77 |

LC had 42 improvements, two ties and 54 regressions versus LL at day 3. The largest regression was 2.18 km on 34612. The day-3 mean and p90 improved slightly from 53.41 and 66.05 km to 53.32 and 65.72 km. Both exceeded S13’s 52.04 and 63.90 km. At day 30 LC minus LL was −20.39 km [−32.72, +6.36], but LC remained 13.27 km worse than S13 at the median. LC’s p90 was 3,243 km versus 2,607 km for S13. Every guarded model retained one 20,000 km domain penalty and four successful errors above 10,000 km at day 30. No earlier guarded forecast failed.

The intervals use 10,000 paired within-parent draws (seed 1717), conditional on available targets and fitted weights. Only LC versus LL at day 3 is primary. The other contrasts lack multiplicity adjustment. Neither two seeds nor one collision establish generalization.

## Subgroups and exploratory results

LC reduced Iridium’s day-3 median from 15.96 to 15.28 km but increased Cosmos 2251 from 4.39 to 5.20 km. Among 95 ordinary objects it fell from 8.35 to 6.83 km. Only three objects exceeded the predeclared 370 m modeled prefix loss threshold. Their median stayed at 506.56 km. Two were guarded fallbacks. Among the five below 445 km it rose from 157.97 to 160.15 km. This experiment provides little information about the most sensitive regimes.

MC versus MM changed the day-3 median by −0.60 km [−2.07, +0.40] and the day-30 median by −29.20 km [−92.84, +23.64]. Against S13 its day-30 median difference was −14.00 km [−55.12, +24.39]. Its p90 of 2,634 km was worse than S13. Guarded single-seed medians at day 30 were 189.85 and 174.66 km, on opposite sides of S13. Averaging physical parameters before nonlinear propagation can yield a different median from either seed. MC remains exploratory.

## Reproduction

Use the research environment in [TASKS.md](TASKS.md) with S15 and S16 outputs retained. Run python -m with each module in order.

~~~text
research.s17_train
research.s17_score
research.s17_report
research.s17_sensitivity
~~~

Under results/s17-v1, fit-v2 holds 48 optimizer checkpoints and per-object traces. The original fit directory preserves an interrupted import attempt before training. The score folder contains locked parameters and combined scores. Report tables include batches, influence, summary, paired and changes. The sensitivity folder contains the post hoc guarded seed comparisons. Preserve results/s15-v1/data/blocked.json for future exclusions.
