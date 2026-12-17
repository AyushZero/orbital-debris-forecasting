# H22 | Causal history features for 30-day radius prediction

Development uses the 56 previously inspected H21 cutoffs, with particular attention to 122
and 317. Freeze before inspecting shifted starts 24, 34, 44 and 49 (eight cutoffs each
every 40 days in 2025). Same launches and overlapping windows mean sensitivity testing,
not independent confirmation. Reserve the H17 calendar for 2026 transfer and propose a
separate supplementary 2026 schedule starting at 37 (ending on 317) subject to complete
weather, approved elements and label availability. Do not change older protocols.

Fit log(1+error km) 90th quantile trees on 2024 H16 and H20 histories every five days
from 35 to 325, retaining the archive's original match and origin rules. Same-object
past training is deliberate. No object ID, date, target epoch or weather after origin
is an input to the new model. Age is cutoff minus origin. Revisions are relative to
14 and 28 day medians. Hindcasts end at origin. A local finite difference with respect
to B-star projects previous position residuals onto a drag-sensitive direction.
Treat this as a noisy mismatch proxy. Missing history is passed as NaN.
Ablate age, revisions or propagation history by refitting. The base model retains
geometry and current B-star. Full model and ablations use identical tree settings.

Primary guard is max(bounded, geometric mean of bounded and learned radius), capped
at 2.25 times bounded. Also report standalone ML, bidirectional blend respecting the
95% fixed floor, and a revision shock rule. Shock boosts bounded by at most 100% when
positive revisions and inferred drag mismatch agree, decaying with age. All formulas
in sealed source. Compare with H21 bounded, stress and fixed on each cohort separately.
Seek higher equal-weight mean minimum coverage than bounded and lower mean 0.90 pinball
loss than fixed on both shifted cohorts. Also report loss vs bounded, median radius,
individual worst, windows below 80%, omission sensitivity, late dates and exclusion of
all dates within 10 days of either failure. Preserve failures and all ablations.
