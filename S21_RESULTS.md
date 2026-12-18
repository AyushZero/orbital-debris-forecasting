# S21 | Does the wider drag estimate survive changing conditions?

**Advance the S20 historical selector to transfer protocol and leakage review only.** The selector passed the [frozen screen](S21_PROTOCOL.md). The always-wide fit failed one criterion despite a better pooled median. Keep guarded S13 and coupled physics as comparators. Defer encoder integration and keep fresh labels locked.

The largest limitation was low-perigee motion when atmospheric density changed after fitting. All three estimators continued to predict positions in 13 stressed cases where the synthetic reference left the altitude domain. Comparisons of endpoint distances cannot capture this failure.

## Controlled experiment

We crossed three perigees (350, 550 and 800 km) with four physical drag multipliers (0.5, 1, 2 and 4). Each of the 12 combinations had a clean control and 13 stresses. All 36 clean estimates reproduced S20. The 168 scenarios used 126 distinct historical input settings. Identical inputs arise deliberately from the drag-density product and paired futures. The 1,008 outcome records represent three estimators at two horizons, including undefined distances.

We generated ten days of history backwards with 60 s steps, held the true endpoint fixed and separately changed density, solar pressure, observation cadence and endpoint errors. Four seeded noise draws per combination used independent longitude displacement and semilatus rectum errors with SDs of 1 km and 20 m. The combined case used double historical density returning to nominal, double solar pressure, irregular cadence and the first noise draw. We locked estimates before simulating forward reference trajectories with 30 s steps. Forecasts used the S20 60 s solver. Both sides share the same underlying force model and weather persistence. Scenario counts and percentiles describe this grid. The noise group has four draws and therefore more weight than a single stress. Repeated scenarios cannot support population confidence claims.

## Forecast results

Position discrepancies in km on identical valid reference cases, excluding clean controls.

| Day | Method | Valid / total | Median | Mean | p90 | Maximum |
|---|---|---:|---:|---:|---:|---:|
| 7 | Coupled | 156 / 156 | 15.80 | 762.01 | 2,341.76 | 13,325.28 |
| 7 | Wide | 156 / 156 | 5.17 | 752.03 | 2,341.76 | 13,325.28 |
| 7 | Selected | 156 / 156 | 5.17 | 752.01 | 2,341.76 | 13,325.28 |
| 30 | Coupled | 143 / 156 | 91.40 | 1,296.00 | 2,362.48 | 13,457.31 |
| 30 | Wide | 143 / 156 | 48.59 | 1,162.50 | 2,034.64 | 13,457.31 |
| 30 | Selected | 143 / 156 | 54.34 | 1,160.31 | 2,086.45 | 13,457.31 |

The primary wide-minus-coupled day-30 median difference was −42.81 km (78 improvements, 13 ties, 52 regressions). Selected minus coupled was −37.06 km (61 improvements, 55 ties, 27 regressions). The largest regression for each was +1,763 km in the combined case at 550 km with multiplier 2.

| Day-30 stress | Valid / total | Coupled median | Wide median | Selected median |
|---|---:|---:|---:|---:|
| Persistent density bias | 22 / 24 | 64.04 | 10.09 | 13.04 |
| Density returns to nominal | 22 / 24 | 452.96 | 586.01 | 586.01 |
| Solar pressure | 22 / 24 | 81.89 | 31.61 | 32.02 |
| Irregular observations | 11 / 12 | 60.73 | 12.44 | 12.44 |
| Sparse observations | 11 / 12 | 333.93 | 333.93 | 333.93 |
| Endpoint noise | 44 / 48 | 66.33 | 34.57 | 34.57 |
| Combined | 11 / 12 | 497.29 | 762.09 | 762.09 |

The screen required pooled median improvement and no increase in pooled mean, p90 or forecast exits at both horizons. Within each day-30 stress it checked p90 and exits only. When density returned to nominal, wide p90 rose to 10,255.92 km versus 10,228.25 for coupled. Selected tied coupled on that metric. The selector therefore passed despite worse medians in the reverted and combined groups.

**Domain mismatch.** No forecast left the domain, so no 20,000 km candidate penalty applied. At day 30 the reference left the domain in 13 stressed cases and one clean case, all at 350 km. Those endpoints have no reference position. Twelve stressed exits were at physical multiplier 4, and one was at multiplier 2 with persistent double density. Among valid day-30 cases, selected medians were 1,648.56 km at 350 km versus 32.19 and 33.84 km at 550 and 800 km. A domain exit cannot verify physical reentry. A future evaluation should separately count missed reference exits.

## Recovery and confounding

The 156 stressed histories included 13 phase rejections and 12 sparse fallbacks. All phase rejections occurred at 350 km. The selector used wide in 89 cases. Mean absolute multiplier errors against physical drag were 0.779 coupled, 0.681 wide and 0.680 selected. Errors against historical drag times density were 0.898, 0.583 and 0.583.

With persistent density bias the selector improved effective-product error from 1.078 to 0.689 but worsened physical error from 0.972 to 1.061. Equal effective products generated identical histories and estimates at fixed geometry, solar pressure, cadence and noise. At 350 km with physical multiplier 0.5 and double historical density the selected estimate was 1.000. Returning density to nominal produced a 13,457 km miss. These orbits alone cannot distinguish the two factors.

**Post hoc checks.** The two density groups each have 22 valid day-30 endpoints but only 21 in common. On those 21 paired histories, selected median discrepancy rose from 11.83 to 469.15 km when density reverted. Nineteen worsened. Coupled rose from 64.04 to 436.77 km. Removing each orbital setting in turn preserved the selected median advantage, but removing the 350 km, multiplier 2 block reversed the pooled p90 check. Selected passed 11 of 12 omissions, wide zero. These diagnostics leave the original rule unchanged.

## Review of existing catalogue failures

These six objects were identified before the synthetic tests. Values are day-30 catalogue discrepancies in km from S19 and S20. No new outcomes were opened.

| ID | Coupled | Selected | S13 | Historical diagnostic |
|---|---:|---:|---:|---|
| 34105 | 89.90 | 461.99 | 69.52 | Wide improved the 2.52-day check from 14.87 to 1.94 km. Drag stayed near 5 after refitting. |
| 34444 | 20,000 | 20,000 | 20,000 | Phase rejection, then domain penalty |
| 34514 | 11,223.41 | 11,057.87 | 11,214.17 | Wide at all three upper bounds |
| 34612 | 10,462.42 | 1,542.00 | 10,446.81 | Wide drag 4.24 and both lower state bounds |
| 34768 | 11,757.35 | 11,640.40 | 11,753.97 | Wide at all three upper bounds |
| 35490 | 10,898.93 | 10,898.93 | 10,898.93 | Phase rejection and uncorrected fallback |

The 34105 ranking reversal occurred with very similar earlier and refitted drag estimates (4.986 and 4.969). A strong short forecast and stable estimate do not guarantee long-horizon accuracy. For 34514 and 34768 the earlier improvements were only 1.26 and 2.20 km. A future study should distinguish genuine drag support from compensation for other errors.

## Reproduction

Use the local research environment with PYTHONPATH=.deps and OMP_NUM_THREADS=1. Retain S15, S19 and S20 artifacts.

~~~text
python -m research.s21_fit
python -m research.s21_score
python -m research.s21_report
python -m research.s21_sensitivity
python -m pytest -q
~~~

The local results/s21-v1 folder contains fit/choices.csv, score/individual.csv and 12 resumable blocks at each stage. Report tables include summary, paired, recovery, cases and decision.json. The sensitivity folder contains common.csv and influence.csv. Reuse the commands to verify and resume saved work.
