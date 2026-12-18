# S24 | Contact probability under controlled state uncertainty

**The fast encounter-plane calculation passed the nine interior checks. At a window boundary it overestimated contact by 9.81 percentage points.** Use the finite-window simulation when the tool flags the plane calculation. These examples assume synthetic orbits, spherical bodies and imposed Gaussian errors. They provide no operational collision prediction for real debris.

## Run locally

With the project's Python dependencies installed, run these PowerShell commands from the repository root. No catalogue archive or trained checkpoint is needed.

~~~powershell
$env:PYTHONPATH = ".deps"
$r = python -m research.encounter examples/encounter.json | ConvertFrom-Json
$r.tca_s
$r.miss_m
$r.plane_probability
$r.finite_window
python -m research.encounter examples/encounter_edge.json
~~~

For Python callers use research.encounter.analyze(data, samples=65536, seed=2424). Both [the interior example](examples/encounter.json) and [the boundary example](examples/encounter_edge.json) use two six-component states at the same epoch in a common inertial frame. Within each state the order is x, y, z in metres followed by vx, vy, vz in m/s. The positive-definite 12 by 12 covariance follows that same order, body one then body two. Its entries are products of the corresponding coordinate units. Off-diagonal blocks represent cross-body error covariance. Supply radius_m as the **sum** of the two hard-body radii and duration_s as the window length from the input epoch. The examples use 0.5 m and 240 s.

Read finite_window.probability and interval95 together. The interval covers Monte Carlo sampling error conditional on the input assumptions. It does not include uncertainty about covariance calibration, shapes, atmospheric effects or the force model. The default command reproduces the recorded interior result exactly on the development machine.

## Method and checks

We extended the [S06 geometry benchmark](S06_RESULTS.md) under a [frozen protocol](S24_PROTOCOL.md). Nominal two-body trajectories and their 6 by 6 state transition matrices were propagated with DOP853. We refined closest approach within the window using S06's range-rate root search and endpoints. At that instant the relative-state Jacobian is the horizontal concatenation of negative primary and positive secondary transition matrices. Multiplying the joint covariance by this Jacobian and its transpose preserves cross-body correlations. We projected the relative position covariance and mean onto the plane normal to nominal relative velocity and integrated the Gaussian over a disk of the combined radius.

The fast approximation allows passage along a full straight line. The second method samples joint initial states, solves the elliptic two-body equations with eccentric-anomaly increments and refines each closest time with local Newton iterations constrained to the window, checking both endpoints. The two methods share the same physical assumptions but use different trajectory algorithms. Cases use the same standard-normal draws for paired comparisons. Exact binomial intervals are marginal for each case.

- 19 scenarios × 65,536 draws = 1,245,184 pair evaluations, with no unresolved numerical paths.
- Nine interior nominal cases matched S06 within 0.0001 s and 0.001 m. None exceeded the predeclared discrepancy threshold of five sampling standard errors under the plane estimate plus 0.0001.
- The largest absolute error over 16 isotropic disk checks against noncentral chi-square probabilities was 2.07 × 10⁻¹³. Two transition matrices agreed with finite differences to a maximum entry discrepancy of 6.32 × 10⁻⁸ in the chosen SI coordinates.
- On 20 sampled paths, closest distances differed from separate numerical integration and scalar minimization by at most 1.81 micrometres. These checks support implementation consistency within the tested scenarios.

## Baseline and sensitivity results

The 30° example has a 1 m nominal miss at 103.25 s and 3,940.58 m/s relative speed. The bodies have independent initial errors with per-axis standard deviations of 0.35 m and 0.003 m/s. The nominal separation exceeds the combined radius, but 6,019 of 65,536 sampled pairs make contact. The simulation gives **9.18%** (95% sampling interval 8.96–9.41%) versus 9.33% from the plane calculation.

| Controlled change to this example | Contact frequency |
|---|---:|
| Baseline | 9.18% |
| Cross-body correlation +0.8 | 3.06% |
| Cross-body correlation −0.8 | 8.18% |
| All initial standard deviations ×0.25 | 0.10% |
| All initial standard deviations ×2 | 5.11% |
| All initial standard deviations ×10 | 0.28% |
| Velocity standard deviations ×0.01 | 8.17% |
| Combined radius 0.25 m | 2.21% |
| Combined radius 1 m | 35.97% |

The response to uncertainty was nonmonotonic. A tightly concentrated distribution centered outside the contact disk puts little mass inside it. Increasing spread can initially increase overlap, then disperse probability beyond the disk. A lower number under larger assumed errors does not establish a safer orbit.

Across the 0.1°, 30° and 90° baseline geometries, contact frequencies ranged from 24.54% to 24.70% for 0.1 m nominal misses and from 9.18% to 9.37% for 1 m misses. All three 10 m cases had zero contacts. Each upper 95% sampling bound was 0.00563%. These samples cannot verify extremely small analytical tail probabilities.

## Where the approximation breaks

In the slow 0.1° pass placed at the start of the window, 32,961 simulated paths minimized at a boundary. The full-line calculation included passes that could already have happened. It gave 39.34% versus 29.53% (29.18–29.88%) within the window.

A post hoc check used the same initial isotropic position uncertainty and deterministic tangent velocity. Half the draws initially approach and can reach the encounter disk. The receding half must already be within the contact sphere. With zero mean along the velocity direction, symmetry gives half the disk probability plus half the three-dimensional ball probability. This half-line result was 29.69%. Direct straight-line sampling gave 29.53%, with a maximum closest time of 0.153 s. The agreement supports the boundary explanation under these assumptions.

For the slow interior case with velocity SD 0.1 m/s, the velocity warning fired. There were only 36 contacts (0.055%, sampling interval 0.038–0.076%). The fast result of 0.058% lay within that interval. This one test cannot establish a general validity threshold.

The warnings are diagnostics. The calculation supports short isolated approaches up to 300 s with elliptic trajectories below eccentricity 0.2 and perigee above Earth. It cannot guarantee global minimization for multiple passes. It stops on unresolved sampled trajectories. Domain checks, nominal closest approach, covariance and radii must all be physically justified before interpreting results. We did not assign invented uncertainties to S22 forecasts or turn catalogue discrepancies into collision probabilities.

## Reproduction

Run python -m research.s24_study followed by python -m research.s24_edge and python -m pytest -q in the research environment with the original S06 receipts retained. Under results/s24-v1 the scenario definitions and seed are reproducible, each scenario has a checkpoint and receipt, summary.csv contains frequencies and intervals, checks.csv contains numerical differences, and edge-check/result.json preserves the independent boundary check.
