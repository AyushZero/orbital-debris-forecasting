# Fragment simulator and orbit fitting

[Explore the local run](results/simulator-v1/seed7-n12-rms10/viewer.html) · [Synthetic recovery](results/simulator-v1/seed7-n12-rms10/recovery.csv) · [Real catalogue comparison](results/simulator-v1/orbit.csv)

## What our own learned propagator does

We reanalysed the existing [matched follow-up](SEED_AND_ENCODER_STUDY.md). Each of three holdouts selected 64 objects. Only 135 of 192 have forecasts and labels for every method and seed. The comparisons below use the same 30-day catalogue target for each object. First subtract the fixed physics error from each joint neural ODE seed's error, then take the median over seeds for each object. A negative change is better. This measures training stability. It is neither a vector ensemble nor a new test set.

| Holdout | Scored | All five better | All five worse | Median paired change, km | 90th percentile change, km |
|---|---:|---:|---:|---:|---:|
| Joint 2009 | 49 | 45 | 3 | −25.4 | −6.0 |
| Cosmos 1408 | 50 | 35 | 15 | −482.2 | +2914.7 |
| Fengyun | 36 | 27 | 9 | −28.6 | +22.6 |

The remaining 2009 object had mixed outcomes. The joint model helped frequently, but Cosmos 1408 has large absolute errors. The median over objects of their median seed error was 8505 km for joint versus 7920 km for the encoder alone. That contrast differs from the median of paired changes. Do not select weights on these outcomes. Future fits must account for the 57 exclusions and compare tail errors alongside typical errors.

## Synthetic breakup to forecast

The initial experiment asks whether a known release state and noisy early observations suffice to recover individual drag and velocity changes. It uses no SGP4 calls, catalogue inputs or learned weights. The existing Hybrid solver in fixed mode supplies the physics. Nonlinear least squares is the first inverse baseline for future ML comparisons.

* Start with a circular 500 km, 53° orbit in an ideal inertial frame. Release 12 point fragments from one position. Allocate 100 kg by a symmetric Dirichlet draw with concentration 2 per fragment. Center isotropic Gaussian velocity changes by mass, then normalize to 10 m/s mass-weighted RMS. This conserves mass and linear momentum and injects 5 kJ of relative kinetic energy. The energy is prescribed. No impactor, material failure or real size distribution has been inferred.
* Draw individual area-to-mass ratios independently log-uniformly from 0.005 to 0.08 m²/kg. Propagate with central gravity, J2, rotating-atmosphere drag, drag coefficient 2.2 and a synthetic exponential atmosphere with density 1e−12 kg/m³ at 500 km and scale height 60 km. Truth uses 30 s RK4 steps and fitting uses 60 s. The median 24-hour step difference was 0.117 m.
* Use positions every ten minutes with independent 10 m Gaussian noise per coordinate through hour six. Fit three velocity components with either fixed area or one extra log-area parameter bounded to 0.002–0.2 m²/kg after exponentiation. Each fit uses the known release time and position, without enforcing momentum across inferred kicks. Score the remaining 18 hours against the noise-free synthetic trajectories.

| Method | Median velocity-change error, m/s | Median absolute area ratio error | Median error over future epochs then fragments | Median 24 h error |
|---|---:|---:|---:|---:|
| Shared 0.02 m²/kg | 0.01332 | 73.29% | 2133 m | 6336 m |
| Individual | 0.00143 | 1.73% | 58 m | 164 m |
| Individual, density 20% low | 0.00143 | 25.39% | 58 m | 164 m |

With only drag sensitive to area, multiplying density by 0.8 and area by 1.25 leaves acceleration unchanged. This is a controlled check of the ambiguity. The synthetic gain does not demonstrate real-world performance. Both generation and fitting share force assumptions, all tracks have dense early observations and only one release seed has been evaluated.

## Run locally

Use the Python research environment from the project root. The first command reads the existing matched table. The other two need no external datasets.

```powershell
python -m research.own_orbit
python -m research.simulator
python -m research.simulator_view
```

Open viewer.html locally. The highlighted trail follows a synthetic fragment relative to an intact reference orbit. Both coordinates use km with independent scales. The readout uses three-dimensional separation. Each JSON checkpoint contains the injected velocity, positions and fit results. The viewer reads tracks.npz and recovery.csv. Resume with the same command. To vary the scenario, use e.g. `python -m research.simulator --seed 8 --count 16 --rms 5` and pass the printed directory to `python -m research.simulator_view`.

## Next experiments

1. **S04** Freeze a training-only comparison of fixed, encoder, joint and constrained drag fits. Check whether initial-state uncertainty, density or drag explains the large errors. Report paired median, upper tail, missingness and failures by cloud. Reserve untouched event data before tuning.
2. **S05** Stress-test the simulator across seeds, sparse observation schedules and uncertain release times. Compare simulated and observed cloud distributions after modelling detection and tracking delays. A catalogue first appearance is not a measured breakup velocity.
3. **S06** Add controlled encounter scenarios with a second trajectory, continuous closest-approach refinement, known miss-distance tests and explicit object sizes. Keep impact-driven breakup separate from post-breakup conjunction screening. Estimate collision probabilities only if relative-state uncertainties and validation data support them.
