# S05 | When can a synthetic breakup be reconstructed?

## Observation availability

The [timing audit](results/s05-v1/timing.csv) uses first retained catalogue epochs. Median delays are measured in days from midnight UTC on the recorded event date. The day boundary introduces up to a day of uncertainty. These delays reflect catalogue creation, retention and archive selection as well as physical tracking.

| Cloud | Objects | Median delay, days | Three epochs in first 30 h | Three within 6 h of first epoch |
|---|---:|---:|---:|---:|
| Fengyun | 2375 | 77.4 | 0 | 1 |
| Iridium | 511 | 48.5 | 0 | 0 |
| Cosmos 2251 | 1227 | 65.4 | 0 | 0 |
| Cosmos 1408 | 1783 | 45.9 | 0 | 5 |

Even a 30-hour window from midnight covers the first six hours after any release on that date. No tracked object met the three-observation minimum in that window. The following experiments assume much earlier and denser measurements. Validating the simulated impulse distribution against real releases remains open. It would require independent early observations, release and parent state information, and a model of detection and selection.

## Controlled design

The [protocol](S05_PROTOCOL.md) specifies three 12-fragment releases and matched noise across six fits per fragment. Each release conserves mass and momentum by construction. Its mass-weighted RMS impulse fixes the kinetic energy of relative motion at 5 kJ. This is a prescribed synthetic distribution, with no impact-energy partition model. The generator and inverse share a deterministic J2 and drag model and a known atmosphere. The fit estimates a velocity impulse in inertial coordinates and, except for the fixed control, a positive effective area per mass. The delayed assumption propagates the parent for 60 seconds before applying the fitted impulse. Estimating release time allows a 0–120 second delay, placing the true value on the lower bound. This favorable constraint can bias recovery.

Run python -m research.s05_release in the project environment. [Individual fits](results/s05-v1/individual.csv) include impulse vectors, mass, areas, time, optimizer status and endpoint error. [Summary](results/s05-v1/summary.csv) includes release-specific medians. Reissue the same command to reuse fragment checkpoints.

## Recovery results

All 216 optimizations converged. Entries are pooled medians across 36 fragments. The percentage is the absolute relative error in injected effective area per mass.

| Observations and fit | Impulse error, m/s | Area error | 24 h position error, m |
|---|---:|---:|---:|
| Dense, fixed area | 0.01645 | 59.77% | 7068 |
| Dense, individual | 0.00217 | 1.33% | 172 |
| Hourly, six points | 0.00547 | 2.82% | 297 |
| Hours 4–6 only | 0.00981 | 8.92% | 1258 |
| Hourly, assumed 60 s late | 0.44955 | 64.59% | 6741 |
| Hourly, fitted release | 0.00527 | 2.59% | 297 |

The dense individual fit beat fixed area in each release's median. Delayed release hit the area limit in 9/36 cases. No other fit reached that limit. Estimating the release time brought median timing error to 0.030 s. It did not consistently improve on known release time. For seed 12 the fitted-time endpoint median was 422 m versus 381 m with known release. The three late observations had smaller in-sample RMS than dense tracking (7.2 versus 9.8 m) despite much larger future errors. These simulated trajectories provide evidence of sensitivity to timing, sampling and model assumptions. Three releases do not establish population performance.
