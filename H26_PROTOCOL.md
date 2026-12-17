# H26 | Fixed 30-day diagnostic

Lock before reading the new outcomes. Preserve the original H24/H25 predictions,
labels, training, calibration and primary conclusions. No retraining or threshold
search. Keep test years 2023, 2024 and 2025 separate. Use all six H24 eccentric
launches, starts 24, 34, 44, 49 and eight cutoffs 40 days apart. The two focus
windows are Centaur 14 offset 244 and AMC 14 offset 194 in 2025.

## Clocks and eligibility

Use the last element at or before cutoff, age at most three days, at least three
elements within the last 14 days including origin, eccentricity above 0.1.
Retain counts before and after all screens. Replay the H25 label using the nearest
catalogue epoch within one day of origin plus 30 days. Break ties toward earlier.
Define exact clock by adding 30 days to the origin TLE's split Julian date.
Forecast from the origin and propagate each of the closest strictly earlier and
strictly later catalogue elements to this same clock with SGP4, TEME km.
Require both reference distances at most 24 hours for the primary pair. Also
inspect 12 and 48 hours per side. An exact catalogue hit is reported separately,
never duplicated as two independent references. Preserve failed propagations.

Primary proxy is the linear time-weighted average of the two propagated position
vectors, with weight on the later one equal to left gap / total gap. It is not
truth. Compare the separate earlier and later proxies, equal vector midpoint and
the original nearest reference propagated to the fixed clock. Report Euclidean
reference separation, median, 90th percentile, disagreement relative to radius,
and whether the two references disagree on coverage. Agreement cannot rule out
shared catalogue or SGP4 error. The ±48 h screen can add cases without a saved
H25 prediction. Count those separately and restrict model comparisons to
identical predicted rows.

## Phase and statistics

Using only the origin forecast, derive osculating mean anomaly from the TEME
position and velocity with the satellite's gravity constant. Use four 90-degree
sectors centered on 0, 90, 180 and 270 degrees, respectively perigee, outbound,
apogee and inbound. Treat this as a phase proxy. Tabulate availability by fixed
forecast sector for all eligible origins, plus transitions to the forecast
sector at the actual matched epoch. Compare speeds on identical records.
Audit near-perigee versus near-apogee retention within launches. Standardize
observed rates to the eligible phase distribution where all sectors have support.
This is descriptive and cannot correct arbitrary missingness.

Compare H24 calibrated radii, H25 frozen primary combination, raw exploratory pool
and budgeted pool at unchanged widths. Decompose all matched → common matched →
common fixed so selection and clock changes are distinct. Report coverage, 0.90
pinball loss, radius and window minima. Average within each launch and schedule
over pairs, then equally over launch-schedules. Report empty windows and exclude
them from minima. No aggregate extrapolation to missing groups. Use paired
10,000-draw bootstrap with seed 2601, launch-only and crossed launch/calendar
blocks of 40 and 80 days. Keep four staggered starts aligned. Reject time draws
with an empty schedule and disclose rejection count. Report fixed minus matched
on common records and fixed pool minus fixed H24. Ranges measure historical
sensitivity conditional on fitted methods. No claims of causal bias, independent
truth, independent years or prospective calibration.
