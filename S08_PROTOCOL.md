# S08 | Does the fragment need its own drag correction?

## Development and clocks

Use only the 146 S04 training IDs for development. Fit the original S04 control selector on 41 Fengyun objects and hold out both parents of the 2009 collision together (52 Iridium, 53 Cosmos 2251). This forward fold replaces random cross-fitting to avoid training on later costs. Require the last training label to precede every target origin. The 105 held histories are development data previously inspected. Preserve 120 full-batch epochs and five seeds 0–4 with fit-only normalization, averaging probabilities before the discrete decision. No new supervised labels or tuning during validation.

Use S07 prefix dynamics, linearization, fit bounds, stability checks and weather cutoff. For each fragment store the residual b, Jacobian J and coupled solution before using any endpoint for scoring. In a given cloud only accept other successful prefix estimates when the first observation plus 14 days is no later than the recipient's last prefix epoch. This stricter clock avoids using future knowledge that no later observation arrives in a partial prefix. Assume immediate catalogue publication. Use no forecast errors or future weather for the shared correction. Development donors are conditioned on historical availability by the original training sample. Fresh panels will be selected on prefix availability alone.

## Paired variants

All use identical 60 s full forces, persistence, and the neural model frozen for each panel. Use one bounded regularized linear least-squares step for all state fits, without iterative fine-tuning.

* Fixed uses 0.02 m²/kg and the last catalogue state. Selector uses its learned area without an update. State fits phase and p only at the selector area.
* Individual uses the S07 coupled fit. Shared applies the median of earlier ratios (coupled area divided by selector area) in the same cloud, capped by the same bounds. With fewer than three donors use ratio one. Refit the two state parameters conditional on the chosen ratio by shifting b by J_area times the fractional correction before solving. Thus individual and shared start from the same learned area and use exactly the same residual, derivatives and state regularization.
* Pooled uses the geometric midpoint of the shared and individual ratios with the same conditional solve. Neutral starts the same coupled algorithm at 0.08 m²/kg for everyone. This is the smallest common start that allows the full 0.2 upper limit under the 2.5 ratio cap. The lower bound and linearization differ from learned initialization. Treat this as a sensitivity test of neural initialization.
* For unusable histories revert to the corresponding starting area and raw state. Keep failures at 20000 km. Save the number of donors, bounds, low perigee (below 500 km), absolute curvature above 5 km/day², angle fallback, along-track errors and successful errors above 10000 km.

## Estimands

Primary contrast individual minus shared at 30 ± 1 days, equal mean of cloud medians. Report within-cloud p90 averaged equally, paired wins, failures, and 10000 within-cloud paired object resamples (seed 808). Also report seven days ± 0.5 and the subset with at least three eligible donors and usable fits. Resampling is conditional on frozen shared estimates. Use calendar-week cluster resampling as sensitivity to common timing. These are catalogue discrepancies and do not establish physical recovery. No universal advance unless the primary 95% interval lies below zero without worse point p90, failures or extreme counts. No model selection from fresh scores. Require a separate protocol for fresh panels before their preparation.
