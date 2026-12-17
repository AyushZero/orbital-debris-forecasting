# H17 | Day 260 and the limits of solar adjustments

The combined H16 rule struggled during a sharp change in solar conditions. We found a retrospective adjustment that helped on day 260, but the improvement did not transfer consistently to shifted dates. A fixed multiplier remains a competitive control for the later-year comparison.

![Day 260 flux and coverage sensitivity](results/h17-dev-v1/h17.png)

## September 18, 2025

Eight of nine groups fell below 80% coverage. The table pools the eight affected groups selected after seeing the H16 failures. Day numbers count from January 1 as zero.

| Measure | Day 220 | Day 260 | Day 300 |
|---|---:|---:|---:|
| Matched observations | 241 | 237 | 244 |
| Median catalogue age in days | 0.35 | 0.59 | 0.47 |
| Median discrepancy in km | 86 | 423 | 130 |
| Median H16 radius in km | 325 | 521 | 732 |
| Pooled coverage | 89.2% | 57.8% | 93.0% |
| Covered among the same 186 objects | 168 | 104 | 174 |

The discrepancy rose much faster than the predicted radius. The affected objects had a median of 21 recent records, compared with 19 at the preceding cutoff. The evidence for a catalogue gap is weaker here than on day 120. Among the 237 matched records, 230 had positive transverse residuals, with a median of +423 km for the later fit relative to the SGP4 forecast. The ninth group covered 26 of 30. See [diagnostics](results/h17-dev-v1/diagnosis.csv) and [matched-object comparisons](results/h17-dev-v1/paired.csv).

Mean F10.7 rose from 119.2 over days 250–256 to 157.3 over days 260–286. Mean Ap increased from 10.1 to 16.2. The H16 solar multiplier had already reached its 1.15 cap. The previous-window feedback contributed a further factor of 1.018. These observations are consistent with a common shift in forecast error, but catalogue fits alone cannot establish whether drag, fitted elements or other causes drove the discrepancy. Future weather was used only for diagnosis. See [daily values](results/h17-dev-v1/weather.csv).

## Additional dates and model comparison

The new rule compares a recent seven-day mean F10.7 with the highest five-day mean in the preceding 21 days. It widens the H16 radius for ratios above 1.35. Historical day 260 reached the 1.5 multiplier cap. Across all nine groups on that date, mean coverage rose from 60.31% to 77.34% and mean loss fell from 233.26 to 158.46 km. Mean group median radius grew from 702 to 1,053 km. This date motivated the rule. See the [protocol](H17_PROTOCOL.md) and [day 260 scores](results/h17-dev-v1/learned/day260.csv).

We then tested eight cutoffs per schedule starting on days 25, 35 and 45, spaced 40 days apart. The three schedules overlap and share objects and weather. Feedback restarted for each schedule. The 6,617 matched rows are repeated measurements. Another 12,024 rows were absent, 1,471 stale, 151 short-history and 1,025 missing a target. The replay matched all raw errors within 2e-12 km. See [availability](results/h17-dev-v1/availability.csv) and [replay](results/h17-dev-v1/replay.csv).

| Method | Mean coverage | Mean absolute gap, pp | Mean minimum | Loss, km | Mean median radius, km |
|---|---:|---:|---:|---:|---:|
| Original feedback | 84.85% | 5.59 | 58.76% | 135.53 | 746 |
| H16 combined | 86.76% | 4.19 | 63.47% | 135.01 | 803 |
| Fixed multiplier on original feedback | 87.26% | 4.11 | 63.75% | 133.69 | 815 |
| Peak adjustment on H16 | 87.13% | 4.07 | 63.47% | 135.84 | 815 |
| Exploratory residual learner | 85.14% | 5.76 | 54.65% | 137.02 | 748 |

Each launch and schedule has equal weight. The peak adjustment activated only on day 265. Excluding cutoffs within 20 days of day 260 removes its entire advantage. The fixed multiplier of 1.093159 is the geometric mean of the H16 combined factors. Its source dates overlap with these evaluation periods. See [schedule results](results/h17-dev-v1/macro.csv).

After inspecting those results we fitted an additional absolute-error gradient boosting model to log discrepancy ratios on 10,088 H14 and H15 training-year observations. It used the existing B-star and geometry features plus recent flux and Ap summaries. We bounded the centered factor to [0.5, 2], recalibrated with each H16 group's 2024 matches and applied feedback and the constant multiplier. Its loss on the original H16 schedule fell to 111.95 km, but it performed worse on the three shifted schedules. We retained the original H16 model and fixed multiplier for temporal testing. See [learner scores](results/h17-dev-v1/learned/macro.csv).

## Reproduction and temporal test

Run from the repository root with the existing H14–H16 checkpoints. Stop on errors. The original report run encountered a duplicate CSV column name. The corrected output uses launch for the identifier and group for the H12 radius. The original script and protocol receipt are preserved in the development results directory.

~~~powershell
$env:PYTHONPATH='.deps'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:MPLBACKEND='Agg'
python -m research.h17_diagnose
python -m research.h17 freeze
python -m research.h17 score
python -m research.h17 report
python -m research.h17_learn
python -m research.h17_transfer rehearse
python -m research.h17_plot
python -m pytest -q tests
python -m research.verify_area2
~~~

The transfer rehearsal reproduced all seven H16 methods on 2,246 matched rows. The [frozen test](results/h17-transfer-v1/freeze.json) uses 2025 local calibration, the same nine launches, and cutoffs 20 through 300 in 2026. All [311 required weather days](results/h17-inputs/weather-check.json) are present. The 2026 TLE input is pending. The rehearsal exercised model prediction on cached 2025 observations. Actual 2026 extraction, matching and scoring still need verification.

The [official contact page](https://www.space-track.org/documentation#/contact) directs questions about available satellite ephemerides to SPOC.SPACE.CustomerService@spaceforce.mil. The [unsent draft](results/h17-inputs/request.txt) asks how to retrieve the data for the [406 catalogue IDs](results/h17-inputs/norad-ids.txt). An ODR applies to information outside normal offerings and permission to redistribute data. Keep any subset export clearly labelled. The current transfer runner expects the standard single-member annual archive at data/raw/space-track/tle2026.txt.zip. Once a complete file is available, run python -m research.h17_transfer run under the same environment. Inspect the inventory and missing outcomes before interpreting scores.
