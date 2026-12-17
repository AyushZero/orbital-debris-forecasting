# H24 | Eccentric transfer and paired historical uncertainty

The Meteor 8 audit is diagnostic. Do not learn from retrospective weather or change H23.
Evaluate a separate radius learner for the six H23 launch groups with all observed
eccentricities above 0.1. Hold out all launches from the evaluated cohort together,
including both H12 groups. Use 2024 sources only. Two other launches with isolated
threshold crossings stay in H23. Report those separately as out of scope for the
specialist, not as evidence of its performance. This is exploratory reuse of known groups.

Use H22 matching for 59 source cutoffs (35 to 325 by five). Keep identical 2025
rows and schedules to H23. Record the failure dates 122 and 317 separately.
Compare H23 full, broad and geometric average with dense eccentric-only trees.
Retain H22 features in the plain tree. In the enhanced tree add historical 7, 14
and 30 day SGP4 residual summaries ending at or before origin, and dispersion
of predictions from older element sets at an exactly 30-day clock. No target
epoch enters the predictors. An additional history-only tree excludes current
B-star. The new trees use fixed 90th quantile log-error objectives.

Primary candidate is the enhanced tree with a multiplier obtained exclusively
from 2024. Within each outer source set, leave one remaining cohort out at a
time, train through offset 225 and predict that cohort at 265–325. Require five
days between the last label and earliest validation origin. Use the 90th
percentile of error/radius with equal launch mass, clipped to [0.75,1.5].
Refit on all allowed 2024 rows. Also report unscaled trees and the geometric
mean of scaled enhanced and H23 broad. No tuning on 2025 results. Seek lower
macro 90th-quantile pinball loss than H23 broad with coverage at least 90%,
report size and worst-window changes regardless. Compare H12 explicitly.

Primary starts 24,34,44,49. Secondary starts 28,38 and 37,42 remain separate.
Average across launches and starts equally. Report mean of per-schedule minimum
coverage and worst single window. Retain all nonempty windows. Record missingness.
Report paired changes of loss, coverage and mean radius using 10,000 paired
bootstrap draws (seed 2401) resampling launches, calendar blocks, or both.
Calendar blocks keep all launches and four staggered starts together in each
40-day cycle. Repeat with adjacent pairs of cycles (80 days). Use each resampled
schedule's pair counts as denominators. For minima report launch resampling only
since time resampling changes the set of extremes. Include leave-one-launch,
leave-one-cohort and leave-one-cycle diagnostics. Apply the same approach to
the existing H23 changes on both panels. Percentile ranges describe sensitivity
to observed clusters, not independent validation, a significance test or a
correction for exploratory selection. Six eccentric launches span only four
cohorts with shared training histories and one test year.
