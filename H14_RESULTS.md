# H14 | Learning when the SGP4 error radius needs adjustment

Extra B-star features reduced 90th percentile loss in all eight groups. Coverage remains unreliable in some windows. Keep the unguarded B-star learner as a research candidate. Validate feedback on fresh groups before adopting it.

![Per-group loss and CZ-4 coverage](results/h14-v1/h14.png)

## Design and evidence

The [fixed comparison](H14_PROTOCOL.md) used 6,465 matched 2024 rows from seven H13 groups to fit two quantile boosting models. Each used 80 iterations, learning rate 0.05, at most seven leaves, minimum 40 rows per leaf and L2 penalty 1. Inputs comprised geometry, recent weather, observation age, gaps and count. The second model added signed and absolute B-star, historical median, median absolute deviation, drift, disagreement with the median, relative variability, normalized departure and sign disagreement. The frozen radius already incorporates B-star. This comparison isolates additional use in residual learning. B-star is a fitted proxy and gives no independent measurement of area-to-mass ratio.

Each model rescales the frozen radius, then applies [H13](H13_PROTOCOL.md) neighbourhood calibration using 5,374 matched 2024 rows from the eight new groups. All eight passed the timing screen. The new groups contributed local calibration data. Only the residual learners transfer across groups without fitting on them.

In 2025 there were 4,957 matches across 849 IDs. The [availability table](results/h14-v1/coverage.csv) also records 3,624 absent, 1,565 stale, 103 short-history and 839 missing-target cases. Conditioning on matches can exclude difficult cases. Timing eligibility used both years. Catalogue association does not establish common breakup origin. The analysis assumes immediate TLE availability and measures disagreement with later catalogue fits.

## Results

Each group receives equal weight. Gap is the average absolute deviation from 90% in percentage points. Minimum averages the lowest coverage in each group's eight windows. Radius averages group medians.

| Method | Loss km | Coverage | Gap | Minimum | Radius km |
|---|---:|---:|---:|---:|---:|
| H12 group |152.67|89.01%|1.33|79.74%|718|
| H13 joint |124.66|88.23%|1.82|77.30%|526|
| Weather and geometry |101.26|87.92%|2.09|74.81%|388|
| Extra B-star |90.45|88.63%|1.61|78.01%|402|
| Extra B-star with guard |200.31|93.62%|4.54|87.44%|1,675|
| Exploratory pooled |91.57|89.54%|1.71|79.35%|469|
| Exploratory feedback |91.21|89.42%|1.15|78.15%|413|

Loss fell 27.4% against joint geometry and 10.7% against the matched learner. Titan contributed 143.26 km of the summed 273.74 km reduction against joint. Omitting Titan still gives a 28.4% reduction against joint across the other seven groups. The [paired ranges](results/h14-v1/paired.csv) use 5,000 within-group ID bootstrap draws. All eight 95% ranges against joint exclude zero. Against the matched learner six exclude zero, with Delta 1973 and Thorad inconclusive. These descriptive ranges condition on fitted models and observed windows, with no multiple-testing adjustment. The groups share weather and dates.

The guard's second-largest held-out window scale was too conservative. All three guards worsened absolute gap despite raising average minimum coverage. The H12 group adjustment still beats the primary learner on both coverage metrics. Titan's last two windows contain only six and eight matches. CZ-4 has a substantial failure even at larger sample size, with 52 of 91 covered on day 120 and 81.77% overall. See [windows](results/h14-v1/windows.csv), [strata](results/h14-v1/strata.csv), [all controls](results/h14-v1/macro.csv) and [group scores](results/h14-v1/summary.csv).

## Exploratory follow-up

After seeing the primary scores, we tested two alternatives without searching parameters. Both cap inflation at 25%. The pooled method uses the 90% order statistic over all 2024 held-out window ratios within a group. Feedback begins at log scale zero and adds 0.90 minus observed coverage for each completed window, clipping to [0, log(1.25)]. All matched targets in a window must precede the new origin by at least five days. This requires ongoing catalogue updates.

Feedback reduced the mean gap by 0.47 points at a loss cost of 0.85%. CZ-4 coverage rose to 84.61%, with only 53 of 91 covered on day 120. The average minimum gain was just 0.14 points. These [exploratory results](results/h14-v1/exploratory/summary.csv) reuse 2025 outcomes and require independent replication. The model estimates radius alone. Position accuracy and physical uncertainty remain unverified.

## Reproduction in PowerShell

Retain H12 and H13 dependencies and cached archives. Run from the repository root, stopping on any error. Completed extraction years and score receipts are reusable. Per-group guard files and model source hashes are in [the freeze record](results/h14-v1/geometry.json). Learners are refit deterministically from the hashed training tables. The [replay](results/h14-v1/replay.csv) checked all 10,331 errors to within 2e-12 km.

~~~powershell
$env:PYTHONPATH='.deps'
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:MPLBACKEND='Agg'
python -m research.h14 prepare
python -m research.h14 2024
python -m research.h14_geometry freeze
python -m research.h14 2025
python -m research.h14_report
python -m research.h14_followup
python -m research.h14_plot
python -m pytest -q tests
python -m research.verify_area2
~~~

