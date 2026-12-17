# H21 | Does solar protection generalize beyond day 260?

**Keep bounded protection for later-year testing.** It improved mean worst-window coverage outside the peak period in both cohorts across two sets of shifted schedules. It cost more than solar95 on the initial comparison. No method reliably covered the worst individual window.

The 95% floor means the radius is at least 0.95 times the fixed baseline radius before solar widening. The target is 90% coverage of future TLE discrepancies. This experiment evaluates uncertainty around SGP4. It does not establish absolute position accuracy or collision probability.

## Study design

The [initial protocol](H21_PROTOCOL.md) retained eight H20 and nine H16 launch groups and the H18 learner. Four starts provided 14,575 comparisons. The [follow-up](H21_FOLLOWUP.md) provided 10,884 on three other starts. Both used 2024 local calibration, independent feedback histories per schedule and lagged weather. SGP4 replay agreed within 2e-12 km. Dates, targets and objects overlap across schedules. Counts describe comparisons, not independent examples.

For each group and schedule we took the lowest coverage among retained windows and averaged those minima equally. Loss is mean 0.90 quantile pinball loss in km, averaged with the same weights. Lower is better. The primary screen omitted cutoff offsets 240–280 inclusive. This exclusion does not remove every trace of shared weather or past feedback.

| Set and cohort | Pairs outside | Solar95 minimum | Old peak minimum | Bounded minimum | Solar95 loss | Bounded loss | Fixed loss |
|---|---:|---:|---:|---:|---:|---:|---:|
| Initial H16 | 7,564 | 72.14% | 72.29% | 73.64% | 132.71 | 133.89 | 138.84 |
| Initial H20 | 5,293 | 69.55% | 69.70% | 70.17% | 131.38 | 132.75 | 143.23 |
| Follow-up H16 | 5,673 | 67.84% | 68.06% | 69.56% | 136.10 | 135.81 | 142.45 |
| Follow-up H20 | 4,009 | 64.96% | 64.96% | 66.46% | 137.32 | 137.52 | 151.81 |

Bounded added protection on 23 of 28 initial and 16 of 21 follow-up outside cutoffs. The initial result survived omitting each launch or start and excluding days 220–300. Removing follow-up start 37 reversed the H16 loss advantage by 0.066 km. The initial shoulder alone matched bounded mean minima outside the peak with slightly lower loss. Across all initial dates, old peak still beat bounded on loss and mean minimum in both cohorts. Retain this comparator.

## Late failures and exploratory alternatives

After day 280 the initial bounded coverage averaged 94.04% and 96.75% in H16 and H20. Loss exceeded fixed by 5.28 and 7.69 km. Follow-up late coverage dropped to 81.68% and 79.97%. The absolute-flux gate reduced follow-up late loss in H20 but increased it in H16 and reduced late coverage in both. It failed its joint goal.

On day 317, Titan 65 had zero of 30 covered under bounded. Across all groups, known seven-day Ap averaged 22.86 and flux had risen from 135.53 to 166.29. The excluded three days averaged Ap 66.67. Those days were used only for diagnosis. A causal association cannot be inferred.

The **post hoc stress rule** uses the largest of bounded, old peak and an extra factor on solar95 of 1 + 0.5 times two clipped ramps. The recent-to-older flux ratio ramps from 1.10 to 1.30 and recent mean Ap from 15 to 25. Both use data through cutoff minus four days. Day 317 mean coverage rose from 52.60% to 63.17% and loss fell from 408.05 to 291.48 km. Titan 65 reached only 4/30. Only days 262 and 317 improved loss among six changed cutoffs. This rule was designed after seeing the misses. It needs independent testing. The initial day 122 minimum remained 1/8 for Meteor 8 and 5/31 for Titan 65.

![Equal-launch daily results for all seven schedules. Diamonds show changes from bounded.](results/h21-v1/dates.png)

## Reproduction and handoff

Use PowerShell in the project root with the existing cached inputs. Stop on a nonzero exit. Completed group and schedule receipts are checked on restart.

```powershell
$env:PYTHONPATH='.deps'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:MPLBACKEND='Agg'
$ErrorActionPreference='Stop'
function Invoke-H21Module {
    python -m @args
    if ($LASTEXITCODE -ne 0) { throw "Failed module $args" }
}
Invoke-H21Module research.h21_audit
foreach ($part in 'freeze','H20','H16') { Invoke-H21Module research.h21 $part }
Invoke-H21Module research.h21_report
foreach ($part in 'freeze','H20','H16','report') { Invoke-H21Module research.h21_gate $part }
Invoke-H21Module research.h21_diagnostics
Invoke-H21Module research.h21_plot
Invoke-H21Module research.h21_transfer rehearse
Invoke-H21Module pytest -q tests
```

See [initial scores](results/h21-v1/macro.csv), [follow-up scores](results/h21-v1/gate/macro.csv), [weather diagnostics](results/h21-v1/diagnostics/weather.csv) and [omissions](results/h21-v1/gate/omissions.csv). Each cohort directory contains replay and per-start receipts. The transfer rehearsal checked the historical radii and 2026 weather availability. After H17–H20 transfer, run `python -m research.h21_transfer run`. The existing later-year schedule has only one cutoff after 280 (day 300). It cannot establish late-season reliability by itself.
