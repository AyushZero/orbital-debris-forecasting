# H25 | Orbital phase and a historical radius budget

Freeze before scoring new variants. The H24 outcomes and H25 failure audit informed
the feature idea. Treat both historical years as development. Keep H24 cohort splits,
start sets, 30 ± 1 day matching rule, weights, and 2024→2025 and 2022→2023 separation.
Each test launch and all other members of its cohort are excluded from training and
calibration. No tuning on destination labels or destination mean sizes.

Hypothesis: orbital speed at catalogue updates matters when errors follow the velocity
direction. Estimate typical update speed and its variation from earlier elements.
Normalize earlier propagation discrepancies by speed at the earlier endpoint and
restore scale with recent update speeds. These are proxies for timing mismatch, not
observed timing errors. Never use the evaluation target epoch, its velocity or the
target's existence as an input. Compare the H24 enhanced tree with an expanded
feature tree and a scale-normalized tree. Primary candidate combines H24 enhanced
and normalized radii by geometric mean with equal log weights. Use identical tree
settings. Keep all candidates and the unmodified H24 reference.

Source-year calibration uses the H24 nested folds: inner cohort held out at offsets
265–325, training through 225, at least five days between last label and first origin.
Within each outer fit, the source budget is 95% of the mean H24 calibrated radius
on these validation rows with equal weight per launch. Give each candidate one
constant to hit that same mean. Also show a 90%-calibrated version of the primary
candidate without the budget, H24 uniformly reduced to budget, and H24's geometric
blend with the broad model both as-is and at budget. For the 2024 blend, refit the
H23 broad control on its historical training population excluding both held cohorts,
using only offsets through 225. The 2022 source lacks the H23 broad inputs, so omit
the blend in the 2023 test. Refitting and distribution changes mean realized target
radii may differ from source budgets. Report actual means.

Aim for smaller mean radius, loss no higher than H24 calibrated and coverage at least
90% with no decrease in mean within-schedule minimum coverage on the four primary
starts. Report differences even if the joint goal fails. Also compare at the common
source budget, secondary schedules, failures, Centaur 14 and AMC 14, missing labels,
and windows with at least ten matches. At the two focus launches extend target matching
to ±2 days for previously missing cases only as a separate diagnostic, keeping origins
and radii unchanged. Report extreme bounds for eligible but unavailable targets. Never
treat missing observations as known misses. Use H24's paired launch and aligned
40/80-day block resampling and omission checks. Report paired differences separately
by year. The H24 reports and 2026 holdout remain unchanged.
