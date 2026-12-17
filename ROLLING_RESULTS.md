# When can we trust a 30-day SGP4 forecast?

The strongest result concerns estimating the size of catalogue discrepancies. The adaptive position correction missed its primary objective. The [figure](results/adaptive-sgp4-v1/windows.pdf) shows why a pooled score alone is insufficient.

![Nine windows of errors and coverage](results/adaptive-sgp4-v1/windows.png)

## How to inspect a decision

Open [day 100](results/adaptive-sgp4-v1/cz6a-100/decision.json). The policy used 452 completed day-60 forecasts and chose the history model for all 534 matched day-100 cases. Its median improved by 190.49 km. In [day 140](results/adaptive-sgp4-v1/cz6a-140/decision.json) the selected method worsened the median by 92.81 km. The policy cannot anticipate a change in conditions just because the preceding forecast window has closed.

The [protocol](ADAPTIVE_SGP4.md) was frozen before fitting and is fingerprinted. Leave that file intact within this tag. The following implementation details and changes matter for replication.

- The [initial schedule](results/adaptive-sgp4-v1/coverage.csv) generated 739 training and 844 candidate calibration pairs. The global five-day embargo removed NOAA day 260 and Resurs days 260 and 300 before fitting. Those 252 exclusions remain in the [split file](results/adaptive-sgp4-v1/split.csv). We calibrated on the other 592 observations. The calibration policy starts from raw within each group and uses only earlier eligible calibration windows. It never scores its training residuals to select a correction.
- [Later tests](results/adaptive-sgp4-v1/predictions.csv) include 5,414 pairs across 736 CZ-6A IDs. At 247 origins a 30-day hindcast was unavailable. The learner received a missing flag. All matched test origins had valid consensus and smoothed alternatives. A separate fixed-time ranking replay includes histories with missing future matches. Prior exposure to this event at other epochs makes this an exploratory transfer test.
- The three fitted models use histogram gradient boosting with the settings in [the training script](research/rolling_fit.py). The history comparator uses 12 inputs. The enhanced model adds two angular corrections, consensus scatter, signed hindcast error, hindcast distance and availability. The uncertainty model uses the enhanced inputs. We estimate a radius for the norm of a three-dimensional error at one horizon. This does not give an orbit covariance or encounter probability.
- [Metrics](results/adaptive-sgp4-v1/metrics.csv) compare raw, median B-star, consensus, history, enhanced and adaptive position forecasts. The smoothing arm uses the phase of the median-B-star propagation while retaining the raw radius and plane. The consensus statistic includes the current prediction. The [tie audit](results/adaptive-sgp4-v1/audit/millimetre_ties.csv) treats differences within 1 mm as ties to remove floating-point wins. The primary adaptive arm had 1,864 wins, 1,231 ties and 2,319 losses.
- [Uncertainty scores](results/adaptive-sgp4-v1/intervals.csv) use mean quantile loss. For radius R and observed error E, count 0.9 times the positive excess E − R or 0.1 times the unused margin R − E. Smaller is better. Calibration multipliers are computed separately for raw and selected errors using the earlier groups. The rolling version uses the last two available local windows after a cold start. The [strata table](results/adaptive-sgp4-v1/audit/strata.csv) bins predictions by radius. Repeated objects and event-wide weather make independent-sample confidence statements inappropriate.

## Exploratory follow-up

After seeing H04 results we tested a [history-only radius](results/adaptive-sgp4-v1/audit/controls.csv) and [one-feature controls](results/adaptive-sgp4-v1/simple/summary.csv) with the same training budget. A separate untrained B-star shift proxy uses the distance implied by the clipped angular adjustment with a 1 km floor, calibrated by the historical ratio. Its median radius was 7,001 km and its mean loss was 1,056.58 km. It differs from fitting a tree on the absolute value of B-star.

For the [follow-up ranking](results/adaptive-sgp4-v1/issuance-v2/summary.csv), the forecast time is exactly 30 days after each origin. The blinded ranking files are written before joining later labels. The outcome is the actual discrepancy at the nearest matched epoch within one day, so timing can differ. The [day 60 list](results/adaptive-sgp4-v1/issuance-v2/day-60.csv) includes four ranks per ID. Rank 1 has highest priority. The first attempt stopped on an invalid propagation. Version 2 records each failure separately, for instance [day 60 abstentions](results/adaptive-sgp4-v1/issuance-v2/failed-60.json). The denominator includes histories without later matches whenever SGP4 succeeded. The ceiling of 10% sets the review budget and the worst observed decile in each window. Identical scores break ties by catalogue ID string. We do not know how many missing outcomes would have been large errors. Ranking by absolute B-star captured 307 of 545 observed extremes with 76 unknown outcomes in its 570 selections. The frozen model captured 277 with 58 unknown. Random selection has an expected 54.9 observed hits at this budget. These rankings prioritize retrospective review. They do not measure collision risk.

## Reproduction

Use the existing research environment and the original four 426-day group extracts plus data/clean/weather.json. Run in PowerShell from the project root. Each module checks the saved stage or rebuilds the corresponding outputs. Stop at the first failed check, record it in TASKS.md and rerun the same command after addressing it. Changed training inputs or policy require a new tag. The first preparation step can take a few seconds per group.

~~~powershell
$env:PYTHONPATH='.deps'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:MPLBACKEND='Agg'
python -m research.rolling_sgp4 prepare
python -m research.rolling_fit
python -m research.rolling_eval
python -m research.rolling_audit
python -m research.rolling_rank
python -m research.rolling_simple
python -m research.rolling_figure
python -m pytest -q tests
python -m research.verify_area2
~~~

A useful next experiment is a prospectively frozen comparison on a different event with the same eligibility and abstention rules, including absolute B-star from the outset. Keep forecast-epoch and publication-time limitations explicit. A claim about physical accuracy needs independent positions with their own uncertainty estimates.

