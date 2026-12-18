# Physics-informed forecasting of satellite debris

BTech major project | Guide review | 18 December 2026 | Through S14

## Executive summary

We built an orbital propagator and trained neural networks to estimate corrections for individual debris fragments from their orbital histories. The central question is whether these corrections improve forecasts after observations stop. We also tested how accurately a simulated breakup can be reconstructed and whether a numerical search can recover close approaches.

**Main finding.** A model trained on Fengyun debris from 2007 reduced the median 30-day discrepancy on 105 fragments from the 2009 collision by 22.7% compared with our physical least-squares fit. The paired uncertainty interval includes zero. This is promising development evidence from one event pair.

| S13 chronological experiment | Day 3 | Day 7 | Day 30 |
| --- | ---: | ---: | ---: |
| Matched fragments | 98 | 91 | 105 |
| Fixed physical model | 17.33 km | 51.58 km | 450.34 km |
| Physical least squares | 9.79 km | 24.86 km | 228.64 km |
| Joint neural corrections | 8.62 km | 23.68 km | 176.77 km |

## What the numbers mean

Each cell reports the median three-dimensional distance from a later catalogue position. We use historical two-line element sets (TLEs), which are fitted orbital estimates. Independent precision tracking would be needed to establish absolute position accuracy.

The 30-day comparison was secondary. The joint model improved 73 forecasts, tied one and worsened 31. Its 90th percentile fell from 3,288 to 2,607 km. Both methods incurred one integration failure and four completed errors above 10,000 km. The large errors prevent operational use.

**Current decision.** Keep the coupled physical fit as the reference. Continue testing the learned corrections under conditions poorly represented in training. The project has not established superiority over SGP4, validated real breakup reconstruction or estimated operational collision probability.

---

# From observations to a forecast

## Data and experimental design

We prepared time-ordered fragment histories and space-weather inputs. The studies include Fengyun, Iridium, Cosmos 2251, Cosmos 1408, MICROSAT-R and CZ-6A. Iridium and Cosmos 2251 share one collision. Treating them as separate independent events would exaggerate the evidence for transfer.

The main experiments use the first 14 days of available history. Forecasts start at the last retained observation in that window. A catalogue match near each requested horizon supplies the comparison position. We record missing matches separately. Requiring a later match favors objects that remain observable.

## The physical model

The numerical solver propagates modified equinoctial elements with fourth-order Runge-Kutta integration, typically at 60-second steps. It includes central gravity, Earth’s oblateness through J2, solar and lunar gravity, atmospheric drag and solar radiation pressure. Forecasts persist recent completed-day weather inputs.

Historical least squares adjusts orbital phase, semilatus rectum and effective area per unit mass. Phase describes where the fragment is along its orbit. Semilatus rectum sets the orbit’s size for a given eccentricity. Small errors in either orbital size or drag can accumulate into substantial along-track errors.

## The learned model

A Deep Sets encoder combines time-tagged observations with orbital, weather and fit features. An early selector chose among eight drag multipliers. The integrated S12 model instead predicts continuous corrections and learns from the resulting forecast errors through the numerical solver.

| Learned correction | Maximum change from physical fit |
| --- | --- |
| Phase displacement | 1,000 m in either direction |
| Semilatus rectum | 20 m in either direction |
| Effective area per mass | 0.04 m²/kg, final range 0.002–0.2 m²/kg |

The area parameter affects both drag and radiation pressure. A good trajectory fit can compensate for atmospheric error. It does not independently measure fragment mass, shape or material.

---

# Research progression and controls

## Foundation and reference studies

We implemented physics-only and learned propagation, tested gradients and restart behavior, and ran density-only, encoder-only and joint neural ODE pilots. Pilot comparisons included gradient-boosted residuals and a direct Transformer. Replications varied seeds, folds and weather assumptions. Energy-based drag estimates and fragment selectors provided additional controls.

The H-series studied how to calibrate uncertainty radii around SGP4 catalogue forecasts. Historical transfer and sampling checks showed that the comparison epoch affects measured coverage. H24 remains the historical reference. This branch is paused, and its radii do not enter the learned orbital dynamics.

## S04 and S04g | Early model comparison

On 72 held-out fragments the selector lowered the average of three cloud medians by 40%. Its 90th percentile worsened from 1,766.6 to 1,825.7 km. SGP4 remained closest to the catalogue targets, which use its representation. This experiment used different fragments and aggregation from S13.

| S04 model | Average cloud median at 30 days |
| --- | ---: |
| Fixed physical model | 455.4 km |
| Pilot neural ODE with area encoder | 441.9 km |
| Pilot joint area and density model | 433.4 km |
| Refitted neural drag selector | 273.4 km |
| SGP4 catalogue reference | 83.4 km |

Fitting the initial state from recent observations reduced short-horizon development errors. A comparison on 144 additional fragments did not support adopting the combined state update generally.

## S07 to S09 | Transfer and atmospheric sensitivity

We tested coupled state and area fits, individual versus shared drag corrections, weather assumptions, geographic density variation and shorter fitting windows. The individual correction did not establish a consistent 30-day advantage. On 103 matched S09 fragments, segmentation reduced model-domain exits from four to two but failed the accuracy criteria. A completed integration can still miss by thousands of kilometres.

---

# What neural training changed

## S10 and S11 | Diagnosing the starting state

On 146 withheld training tails with a median duration of 2.48 days, raw, state-only, area-only and coupled median discrepancies were 16.20, 11.75, 16.17 and 7.53 km. A second nonlinear step gained only five metres at the median. An earlier-state consistency rule caught all 12 isolated synthetic orbital-size errors but worsened the only catalogue forecast it changed.

## S12 | Training through the orbital solver

Of 116 training fragments, 107 contributed gradients and 30 additional fragments were reserved for validation. The two-seed joint model reduced the day-3 median from 6.53 to 4.41 km on 27 matches. State-only reached 4.39 km. The joint difference had a paired 95% interval of −4.44 to +1.10 km. These were familiar events.

## S13 | Transfer across time and events

We retrained from random weights using only Fengyun histories. Of 41 prefixes used for normalization, 35 supplied gradients. Training labels ended in June 2007. Collision forecasts began in March 2009. Earlier project work had already examined both events.

| Planned comparison | Median change | Paired 97.5% interval |
| --- | ---: | ---: |
| Joint vs physical fit, day 3 | −1.17 km | −2.26 to +0.45 km |
| Adding day 7 to training, day 7 | +0.86 km | −0.44 to +1.14 km |
| Secondary joint vs physical, day 30 | −51.87 km | −122.03 to +19.17 km |

We used 10,000 paired resamples within parent clouds. Uncertainty across entirely new events remains unknown. Neither planned contrast passed. Two failed initial fits drove the day-3 mean up from 53.28 to 69.65 km despite a lower median.

## S14 | Robustness

Training with withheld and perturbed starts worsened 61 of 96 accepted day-3 fits. The median rose from 8.40 to 8.98 km against guarded S13. All training contributors had perigees above 445 km. The two largest phase-rejection problems occurred at 284 and 254 km. Artificial input errors did not reproduce those conditions.

---

# Breakup reconstruction and collision research

## S05 | Recovering a simulated release

We fitted velocity impulses and effective area per mass for 36 simulated fragments across three releases. All 216 optimization runs converged. Under a known atmosphere and shared simulation assumptions, estimating individual area improved dense-tracking forecasts substantially. Timing errors and delayed observations reduced recovery quality.

| Synthetic observation and fit scenario | Median 24-hour error |
| --- | ---: |
| Dense observations, fixed area | 7,068 m |
| Dense observations, individual area | 172 m |
| Six hourly observations | 297 m |
| Observations in hours 4–6 only | 1,258 m |
| Hourly observations, release assumed 60 seconds late | 6,741 m |

The real archives often begin too late for this inversion. Validation requires early time-tagged measurements, a parent state and defensible release-time uncertainty. The synthetic results do not establish real breakup accuracy.

## S06 | Time and distance of closest approach

The solver recovered the known time to within 0.0001 seconds and distance to within 1 mm in nine idealized interior tests. It also handled two window boundaries. Coarse sampling missed all three constructed contacts. Refinement found all three. Real collision probability requires independently validated relative-state uncertainty and physical sizes.

## Deliverables and next decision

S12–S14 produced 28 trained network runs, 168 epoch checkpoints and 648 optimizer updates. The latest full suite passed 140 tests with one Astropy cache warning. Source code, protocols, selected result tables and research decisions accompany this report. Raw inputs and model checkpoints remain local.

S15 is pending. First audit historical high-drag training coverage, then compare matched training populations or controlled simulations with mismatched forces. Preserve unused fragments for a frozen evaluation. Independent tracking remains a separate requirement for physical validation.

Satellite catalogue and orbital element data courtesy of U.S. Space Command via Space-Track.org. Analysis and conclusions are our own.
