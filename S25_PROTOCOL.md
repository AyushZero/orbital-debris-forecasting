# S25 | Final gap review and development-only experiment

S22 stays sealed. The user requested a literature-informed improvement check before handoff. Levit and Marshall (2011, section 5.1, https://arxiv.org/pdf/1002.2277) propose investigating age weighting and filtering of TLE observations. Test two concrete adaptations with the original S20 coupled estimator and no retraining. These choices are ours. No S22 ID may enter. No tuning after results.

Use the 85 Fengyun and 105 collision withheld-prefix tails and the same 105 collision full-prefix day-30 cases from S20. Reuse only the prior match durations for scoring. No later coordinates in fitting. Verify all 295 coupled controls. All methods retain S20 state and area priors, bounds, single linearization, raw fallback, 60 s propagation, weather persistence and 20000 km failure penalty.

- Coupled uses equal observation weights.
- Recent uses weights 2 raised to minus age in days divided by four, normalized to mean one.
- Robust performs five Huber reweighting steps on the linearized along-track residual after the initial fit. Threshold 4000 m, twice the original residual scale. Preserve the quadratic parameter penalty.
- Both combines recency weights and robust multipliers. Never delete an observation.

Primary diagnostic is both minus coupled median 30-day discrepancy. Use 10000 paired within-parent object draws (seed 2525). Require negative upper 95% endpoint and no worse mean, p90 or failures on all three panels to change the default. Other contrasts are descriptive. No claims of independent validation. Preserve negative results, largest changes and all failures. No additional iterations on these outcomes.

Separately verify a runnable propagation example, robustness to atmospheric uncertainty, the existing breakup and encounter commands and project documentation. This is the planned final milestone.
