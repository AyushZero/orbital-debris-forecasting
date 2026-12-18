# S04 | What did the fragment encoder improve?

**The existing fragment-specific selector reduced the mean of three cloud medians from 455.4 to 273.4 km (40.0%) relative to shared fixed drag.** Its 90th-percentile result was slightly worse. The new training penalty improved that upper percentile but lost typical accuracy, so it failed the [advance criterion](S04_PROTOCOL.md). Keep the control selector for further research.

## First review

We predict the positions of tracked debris about 30 days after the final observation in a 14-day prefix. The neural network sees only historical orbital and space-weather features. It selects one of eight multipliers on a drag-based estimate of effective area per mass. The same full-force numerical equations then propagate each fragment. We measure Euclidean separation from a later catalogue fit. This cannot independently validate true position or physical mass.

| Forecast | Mean cloud median (km) | Mean cloud 90th percentile (km) |
|---|---:|---:|
| Fixed 0.02 m²/kg | 455.4 | 1766.6 |
| Pilot neural ODE, area encoder | 441.9 | 1727.6 |
| Pilot neural ODE, joint area and density | 433.4 | 1667.3 |
| Prior ×4, scalar selected by training cost | 369.3 | 3592.9 |
| Prior ×8, scalar selected by training medians | 319.9 | 2921.4 |
| Existing Deep Sets selector, refitted | **273.4** | 1825.7 |
| New selector with large-error penalty | 297.9 | 1712.2 |
| SGP4 catalogue reference | 83.4 | 692.6 |

The 40% comparison applies to the refitted selector, not to the joint neural ODE. SGP4 remains substantially closer to the catalogue targets, which share its representation. The original pilot networks used different training budgets and one seed here. The two new fits used matched budgets. No SGP4 uncertainty multiplier enters these numerical forecasts.

| Cloud | Fixed median | Control median | New median | Fixed p90 | Control p90 | New p90 |
|---|---:|---:|---:|---:|---:|---:|
| Fengyun | 249.7 | 216.5 | 244.6 | 1448.8 | 2105.4 | 2105.4 |
| Iridium | 714.4 | 438.1 | 425.0 | 2796.3 | 2423.0 | 2423.0 |
| Cosmos 2251 | 402.0 | 165.5 | 224.2 | 1054.8 | 948.6 | 608.3 |

## Evidence and limits

* We excluded pilot and extension IDs from the 240 G fit objects, leaving 146 (41, 52 and 53). All 72 test fragments were outside the G selection and the pilot and extension manifests. We selected 24 per cloud by hash after checking target availability. Of 4,113 source rows, 2,814 had eligible catalogue comparisons. The clouds were familiar, and the two 2009 clouds originated in one collision. This is a retrospective within-cloud study.
* Control beat fixed on 54 objects, tied on one failed propagation and lost on 17. Median metric difference was −182.0 km with a paired 95% percentile range of [−274.1, −94.9]. The p90 difference was +59.0 km [−588.9, +1787.1]. Against the stronger ×8 scalar, the median difference was −46.5 km [−112.3, +30.4]. Evidence for that contrast is weaker.
* The new loss added error in km divided by 1000 to the original penalized log loss. Ten area decisions changed. Three scores improved, six worsened and 63 tied, including one failure. New minus control median was +24.6 km [−23.5, +68.8]. The p90 difference was −113.4 km [−162.0, +229.0], driven by Cosmos 2251 alone. The 10,000 paired resamples quantify variation among objects within these clouds, conditional on the fitted models. They do not establish event transfer.
* All seven numerical methods failed on Fengyun 29745. Its osculating apogee at origin was approximately 3175 km, beyond the 2100 km integration limit. Each failure retained the predefined 20,000 km penalty. Three of 71 successful control integrations still exceeded 10,000 km error. A 90th percentile can miss these extremes.
* Among 71 successful control forecasts the pooled median absolute components in the target radial, along-track and normal directions were 10.5, 255.0 and 18.6 km. This motivates a test of initial-state estimation. It does not identify drag as the cause. For very large phase errors even the radial projection can be large.

## Reproduce locally

Run these commands sequentially from the original workspace with the research dependencies. The pipeline needs the existing G grid, pilot weights, annual CSVs, clean tracks, weather and catalogue references. Rerun the interrupted command to resume. Keep sealed sources unchanged.

```powershell
$env:PYTHONPATH = ".deps"
$env:OMP_NUM_THREADS = "1"
python -m research.s04_fit
python -m research.s04_score
python -m research.s04_report
python -m research.s04_audit
python -m pytest -q tests
```

[Selection flow](results/s04-v1/flow.csv) · [Frozen choices](results/s04-v1/choices.csv) · [Scores](results/s04-v1/scores/individual.csv) · [Summary](results/s04-v1/summary.csv) · [Paired ranges](results/s04-v1/contrasts.csv) · [Geometry audit](results/s04-v1/audit.csv)

## Next research step

S04g should test whether estimating initial orbital phase and mean motion from the prefix reduces along-track error. Start with a physical least-squares control. Compare unchanged initialization, state correction alone, learned area alone and both together. Prevent a fitted velocity correction from absorbing drag by checking conditioning, varying prefix duration and keeping an independent prefix validation segment. Lock bounds and evaluation before seeing any new outcomes. Retain this panel as diagnostic only. Use fresh IDs for scoring and reserve a separate cloud for transfer. Track failures and extreme errors alongside medians. Defer visualization until requested.
