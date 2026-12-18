# S14 | Robustness to unreliable initialization

**Retain the guarded S13 model as a development comparator.** Training with missing and perturbed initial estimates did not improve the primary comparison. Both real day-3 phase rejections had much lower perigees and larger modeled drag exposure than any optimizer contributor. The [predeclared rule](S14_PROTOCOL.md) did not support opening a later-event panel.

## Design

Ten networks trained from scratch on the S13 chronology. Only 41 Fengyun prefixes set normalization, with 35 contributing gradients. The 105 objects from both parents of the 2009 collision had already been used for development. Their labels did not enter these fits. S13 short checkpoints supplied the clean controls. We verified all overlapping physical and clean ensemble scores against S13.

Each model used six epochs, 18 AdamW updates, day-1 and day-3 targets and seeds 12 and 13. In the combined training schedule each fragment appeared twice with an unmodified initialization, twice with the fitted correction withheld and twice with opposite signed perturbations to phase, semilatus rectum and effective area. Both the physical start and encoder inputs changed. The observed history and targets stayed fixed. The two single-intervention controls substituted unmodified starts for the omitted intervention. State-only and area-only networks trained separately. No training integration failed.

For both guarded methods, a rejected physical fit retains the raw state and 0.08 m²/kg area. On accepted fits the network predicts corrections to the fitted state and area. We averaged physical predictions across seeds before propagating. The candidate uses combined augmentation. The reference uses the S13 short joint model with identical fallback.

## Primary result

Across **96 accepted day-3 fits**, the median rose from 8.40 to 8.98 km. The paired difference was +0.58 km [−0.62, +1.72], with 35 improvements and 61 regressions. The worst regression was +2.93 km on 33853. Ten thousand paired draws within each parent, seed 1414, give a 95% percentile interval conditional on the observed histories and fitted networks. There is only one collision event. This result excludes the two known phase rejections by design.

On the 46 accepted day-3 cases touching at least two fit limits, median error increased from 23.92 to 25.38 km. Across all day-3 matches it improved from 5.11 to 4.85 km on Cosmos 2251 but worsened from 13.90 to 14.89 km on Iridium. Secondary contrasts are exploratory.

### All unaltered starts, including fallback

Distances are kilometres from subsequent catalogue fits, using the S13 matching windows. The table gives the physical median and the median / mean / p90 for each guarded neural model.

| Horizon | Matches | Physical | S13 guarded | Augmented guarded |
|---|---:|---:|---:|---:|
| 1 day | 84 | 4.50 | 4.09 / 8.62 / 18.81 | 4.22 / 8.76 / 19.29 |
| 3 days | 98 | 9.79 | 8.62 / 52.04 / 63.90 | 9.15 / 52.36 / 65.32 |
| 7 days | 91 | 24.86 | 23.68 / 104.22 / 165.42 | 22.04 / 104.99 / 168.88 |
| 30 days | 105 | 228.64 | 176.77 / 1,242.83 / 2,607.48 | 193.35 / 1,246.77 / 2,613.95 |

Both guarded models retained one 20,000 km failure penalty for 34444 and four successful errors above 10,000 km at day 30. Earlier horizons had no solver failures. The candidate improved the day-7 median but won only 32 comparisons, with three ties and 56 losses. At day 30 the median change was +16.58 km [−21.38, +42.95], with 36 wins, four ties and 65 losses. Its largest regression was 95.00 km on 35602. The 7- and 30-day checks against coupled physics passed. The primary interval, full day-3 mean and p90, and perturbed day-3 p90 failed.

## Controlled stress and ablations

Day-3 medians in km. The last two columns use the 96 accepted histories. Forced loss resets the initializer while retaining the original history. The perturbation test uses ±750 m phase, ±15 m semilatus rectum and ±0.015 m²/kg area with independently assigned component signs and physical area clipping. We average the two opposite-sign errors per object before computing statistics. These are synthetic interventions, with no assumed real-world frequency.

| Method | Unaltered (98) | Forced loss | Perturbed |
|---|---:|---:|---:|
| Physical start | 9.79 | 16.49 | 10.03 |
| S13 joint unguarded | 8.62 | 16.39 | 9.07 |
| Combined joint unguarded | 9.15 | 15.99 | 9.50 |
| Combined state only | 9.16 | 16.06 | 9.47 |
| Combined area only | 9.69 | 16.43 | 9.94 |
| Withholding only | 9.39 | 16.36 | 9.60 |
| Perturbation only | 8.55 | 15.53 | 8.93 |
| Combined guarded | 9.15 | 16.49 | 9.50 |

The guarded models revert to physics on every forced loss. Under perturbation the candidate p90 rose from 59.58 to 60.14 km. On unmodified inputs the unguarded combined seed medians were 9.51 and 8.90 km. The perturbation-only arm had smaller point medians across the three columns, but its unguarded day-3 mean was 69.87 km versus 52.04 km for guarded S13. It was not a prespecified replacement.

## Natural failures and training coverage

The two phase rejections at day 3 worsened from 506.6 to 788.0 km (33788) and from 2,596.7 to 4,140.6 km (34444) with unguarded combined corrections. The separately trained state-only model gave 507.9 and 2,599.0 km. At day 30 the other two rejected starts had mixed effects. Applying the combined network changed 35046 from 1,090.5 to 1,289.6 km and 35490 from 10,898.9 to 10,870.2 km. The guard leaves all four unchanged. See report/fallback.csv for every available horizon.

A post hoc prefix audit found that all 35 optimizer contributors had perigees between 445 and 870 km. Six collision fragments were below this range. The energy prior at 0.02 m²/kg predicted at most 370 m of cumulative semimajor axis loss over training prefixes. For 33788 and 34444 it predicted 8,150 and 16,189 m at perigees of 284 and 254 km. This feature is a model-derived proxy. It cannot establish measured decay. Withholding a successful fit did not create examples under these atmospheric conditions. Low perigee alone is also an insufficient rejection rule. Three other below-range objects with day-3 targets improved over coupled physics with the S13 correction.

## Reproduction

From the research environment in [TASKS.md](TASKS.md) run python -m followed by each module in order.

~~~text
research.s14_train
research.s14_score
research.s14_report
research.s14_support
~~~

Under results/s14-v1, fit contains the intervention cycle, histories and 60 optimizer checkpoints. Score choices were locked before propagation. The 7,326 scores include repeated methods and interventions. See score/individual.csv, report/{summary,paired,changes,fallback}.csv, report/decision.json and support/{objects,ranges}.csv. Preserve S10 exclusions and S13 checkpoints.
