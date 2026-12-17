# H21 | Historical solar stress test

Freeze before scoring. Reuse H20 and H16 separately with 2024 calibration and H18 learner.
Each start 22, 32, 42, 48 has eight cutoffs 40 days apart in 2025. These shifts reuse
launches, weather, overlapping forecast periods and sometimes labels. Treat as development.
Use full causal feedback history within each schedule even when reporting subsets.

Keep the fixed comparator, solar95 and peak95 unchanged. The 95% is a radius floor relative
to fixed. Target coverage remains 90%. From daily flux through cutoff minus four, compute
P = highest five-day mean in older 21 days divided by recent seven-day mean,
D = older 21-day mean divided by recent seven-day mean. Use a shoulder starting at P=1.12,
slope 0.25, cap 10%. Discount it by half if D <= 1, linearly restoring full strength at D=1.15.
For rising flux use 0.25 times the positive part of 1/D minus 1.08, capped at 6%.
Multiply solar95 by one plus the larger adjustment (bounded). Include shoulder alone and
a selective ablation tapering both adjustments to zero as blend/fixed rises from 1 to 1.25.
These are heuristic choices motivated by H20, without physical parameter claims.

Primary comparison for bounded in EACH cohort excluding cutoffs 240 through 280 inclusive
is higher mean minimum window coverage than solar95 with mean pinball loss below fixed.
Report loss vs solar95, absolute coverage gap, median radius, individual worst window,
fraction below 80%, triggers and sensitivity to removing each start or launch.
Average group-schedule summaries equally. Also inspect all dates, days after 280 and
a wider exclusion 220 through 300. Do not promote an ablation on these same outcomes.
No inference of independent replication or later-year performance.
