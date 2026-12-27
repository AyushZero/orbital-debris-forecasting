# Odyssey · Local simulator guide

[Open Odyssey](http://127.0.0.1:8765/) when the server is running. After installation the simulator works offline.

![Odyssey displaying development trajectories](examples/orbit_lab/odyssey.png)

## Fresh clone

On Windows, install Git and 64-bit Python 3.11. Run these commands in PowerShell from the directory where you want the project. You can skip the first two lines if you already have the latest main branch open at the repository root.

```powershell
git clone https://github.com/AyushZero/orbital-debris-forecasting.git
Set-Location orbital-debris-forecasting
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-research.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m orbital_lab.server
```

Leave that terminal open. The first run compiles numerical routines and can take longer than subsequent launches. After setup, only the last line is needed. Use Ctrl+C to stop. For a quick check, pick **SAT-002**, click **Breakup**, then **Restore parent** and **Collision**. The inset should show fragments spreading in both runs.

On other platforms, or to verify the research comparison and simulator tests, run the following from the repository root in an activated Python 3.11 environment.

```sh
python -m pip install -r requirements-research.txt
python -m research.replay_attribution
python -m pytest -q tests/test_orbital_lab.py
python -m orbital_lab.server
```

**Satellites** opens first and uses numerical J2 and drag propagation. To run the trained research candidate, choose **Tracked cloud → Shared Neural ODE**. Without the local synchronization archive, that mode shows **ARTIFICIAL** tracking histories derived from the artificial sequence in examples/orbit.json. Each population selects a different seeded demonstration and its corresponding trained fold. The displayed trajectories and passes in this mode are invented software fixtures. The Models table still gives the original development medians from the exported paired errors. The JSON export marks these fixtures with `artificial: true`. Replay settings in the same data mode.

The breakup and controlled encounter use the same numerical models in both installations. The portable copy includes the sampled log-density profile and aggregate spread targets. [Integration evidence](examples/orbit_lab/) records the original archive-backed run. Reproducing the tracked trajectories and the full validation command requires separately authorized local archives. No validation event is required to run the simulator.

## Start or stop

Run from PowerShell in the project root. The launcher opens the browser. Keep its terminal open while using the app and press Ctrl+C there to stop that instance.

```powershell
Set-Location Z:\Major
.\Start-Odyssey.ps1
```

For a second instance use `-Port 8776`. Use `-NoBrowser` for tests. When a background instance is already listening, just open the link. To close that instance safely, identify the listener on 8765 and confirm the command line belongs to this project before stopping it.

```powershell
$listener = Get-NetTCPConnection -LocalPort 8765 -State Listen -LocalAddress 127.0.0.1
$server = Get-CimInstance Win32_Process -Filter "ProcessId=$($listener.OwningProcess)"
if ($server.CommandLine -match ' -m orbital_lab\.server --no-browser --port 8765$') {
    Stop-Process -Id $server.ProcessId
}
```

## Console

The dotted globe uses Natural Earth 110m land outlines from the supplied Odyssey.html. Drag or pinch to navigate. Map toggles the photographic globe. Follow keeps the selected trajectory in view. Focus switches to a relative view with a distance scale. The console scrolls independently on desktop and moves beneath the globe on narrow screens. Scroll to Analysis for model comparisons and close approaches.

The displayed inclination, eccentricity and period are instantaneous two-body estimates derived from the interpolated state. The gravity readout is the central term. Exited counts objects outside model validity at the current time. Pairs counts screened approaches over the entire displayed window.

## Trigger an event

Odyssey opens on **Satellites**, a seeded fleet of simulated intact objects at initial altitudes of 350–900 km with assumed area-to-mass ratio 0.01 m²/kg. Select any visible point or choose its ID. Set target mass and fragment count. **Breakup** releases the packet at the current position and velocity. **Collision** adds a simulated equal-speed impactor at that position. Its velocity rotates from the target velocity toward the orbit normal through the specified angle. No observed collision is implied. In **Tracked cloud**, these actions model a hypothetical secondary event on an existing debris object. The entered mass is an assumption.

The server computes the chosen window when you trigger the event. Playback starts automatically from event time zero at 60× by default. Choose 1× for wall-clock speed. The inset tracks the selected fragment with an adaptive width in km. The outermost points can fall beyond its edges. Use **Focus** to enlarge relative motion, **Replay event** to rewind, or **Restore parent** to return to the original clock and selection. Each event creates one reversible branch. Export before restoring to keep a copy.

The tracked model supplies the initial state from the displayed Hermite segment. Fresh fragments lack a tracking history, so their propagation uses Cartesian J2 and rotating drag in an approximately inertial frame with a fixed MSIS profile. Other objects continue on their original models. The density control affects new fragments. The event uses the constrained collision prior as a dispersion scenario for both buttons. Collision conserves total momentum including co-moving unresolved mass. The energy available for relative kicks is limited by both the user cap and the center-of-mass kinetic energy available from impact. Equal caps can give identical kicks with different cloud center velocities. Fragment yield and collision occurrence are prescribed. The first ten minutes are excluded only for pairs born together. The evolution plot measures the new packet, while the pass list covers the entire displayed scene.

## Other workflows

1. **Tracked cloud.** Choose a development parent and a model. Start day is relative to the common issue time, event day 120 in archive mode or the final artificial epoch in portable mode. Press Run simulation. Drag the globe to rotate, scroll to zoom, select an object and scrub time. Use Focus for relative positions. The active count excludes invalid states. An exit does not confirm reentry.
2. **Breakup.** Rewind to zero to see the common release point. Try a 24 h window at 320 km with density multiplier 2, then compare with the same seed at 450 km. Inspect Release for the mass and energy accounting. A population selected as a dispersion target changes the scale, not the orbital identity or age of the synthetic cloud. Reconstruction lab is a separate, fixed synthetic identification exercise. It provides its own export.
3. **Encounter.** Compare the interior and window-edge crossings. Set the assumed combined radius, covariance scale and inter-object correlation. Inspect closest approach, then compare the plane and finite-window estimates. The latter samples 32,768 trajectories. The interval quantifies Monte Carlo sampling error conditional on the supplied two-body model.

**Passes** lists the closest pass per pair over the available screen, including boundary minima. Select a pass to jump to its refined time. For a cloud pair, Pair uncertainty study requires user-entered relative position error and combined radius. It samples constant isotropic relative offsets over ±30 seconds with no velocity uncertainty. Its bounds include sampling and interpolation within the assumed model. It can be unavailable near an edge. Zero sampled hits does not establish zero risk. No catalogue collision probability or operational alert is inferred.

**Export** saves the last computed configuration and sampled states, metadata, trends and passes as JSON. Apply changes before exporting. Times are elapsed seconds, Cartesian states are [x, y, z, vx, vy, vz] in km and km/s. Null states indicate unavailable samples. Trends are [seconds, count, altitude p10, median altitude, altitude p90, RMS distance from centroid] in km. Pair indices are zero-based. The selected-pair study and reconstruction have separate exports. To replay a saved scenario, submit just its config to the running local server.

```powershell
$saved = Get-Content -Raw -LiteralPath '.\odyssey-tracked-7.json' | ConvertFrom-Json
Invoke-RestMethod -Uri 'http://127.0.0.1:8765/run' -Method Post -ContentType 'application/json' -Body ($saved.config | ConvertTo-Json) -OutFile '.\replayed-run.json'
```

## Interpretation and boundaries

- The three learned or fitted rate models and WGS72 SGP4 start from the same last available general perturbations record. Each learned model excludes the event shown, grouping both 2009 parents together. The Models tab compares saved full matched development panels. The interactive sample is seeded independently. The neural predictor requires history and does not consume a fictitious tracking record at breakup. R6.1 and other validation populations are absent.
- The tracked globe uses TEME with approximate sidereal rotation. The controlled cases use an inertial frame with an illustrative Earth orientation. Playback, marker size, trails and lighting are visual aids. Close-approach distances use the numerical state vectors.
- The synthetic packet samples 0.11–2 m characteristic lengths, effective area-to-mass ratios and conditional speeds. It rejects overweight draws, leaves unresolved mass co-moving with the parent, subtracts the mass-weighted mean kick and limits relative kinetic energy. User inputs specify the count and available ejection energy. These constraints change the prior. The generator does not infer impact energy, fragment yield, residual body motion or a real breakup epoch.
- First archived mean axes are converted into equivalent tangential-speed offsets by a first-order circular-orbit approximation. A fixed ID split separates fitting and checking the interquartile range. Variable observation delay, survival and tracking selection confound this observable. The energy constraint overrides a requested dispersion. The simulator propagates a synthetic 53° circular release using RK4, J2 and rotating drag with Cd 2.2. A single orbit-averaged MSIS profile from 15 December 2021 is scaled by the user. Density is clamped above 1,100 km. Integration stops below 120 km. The first 600 seconds are excluded from pair screening because of common origin.
- The reconstruction fixture uses a known parent, a 0–300 s time bracket, five in-domain fragments, six hours of synthetic positions, and an exponential atmosphere. Its Cartesian generator and equinoctial inverse share force assumptions. The 24 h position check is a model-consistency test.
- All-pairs screening uses the chord with a conservative bound for the cubic Hermite segment, then checks stationary points of squared separation and segment ends. This bounds interpolation within the sampled model, not the unknown physical trajectory. A finite display window can miss other encounters. The controlled probability solver uses a 12-dimensional joint initial covariance, variational propagation, encounter-plane integration and short-window two-body sampling. Never use these demonstrations to make manoeuvre decisions.

## Full reproduction with local archives

Use the existing Python 3.11 installation and local .deps. Run evidence generation in a fresh folder to preserve prior results. The NASA input fixtures and local xlrd reader are under results/r5-v1. The browser checks use Chrome with the locally installed Playwright Core package. Each browser check writes a new timestamped folder under results/odyssey-ui.

```powershell
$env:PYTHONPATH='.deps'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
python -m pytest -q tests
python -m orbital_lab.validate --out results/integration-replay-01
$env:NODE_PATH='Z:\Major\results\integration-v1\browser\node_modules'
node orbital_lab/browser_test.cjs 8765
```

[Validation outputs](examples/orbit_lab/) · [Odyssey preview](examples/orbit_lab/odyssey.png) · [Source](orbital_lab/)

## Methods and assets

The release priors adapt [Johnson et al., EVOLVE 4.0](https://doi.org/10.1016/S0273-1177(01)00423-9) and the [published spacecraft A/m mixture](https://amostech.com/TechnicalPapers/2008/Orbital_Debris/Stansbery.pdf). The distinction between [conjunction screening](https://www.nasa.gov/cara/step-1-conjunction-event-prediction/) and [risk assessment](https://www.nasa.gov/cara/step-2-close-approach-risk-assessment/) follows NASA CARA guidance. The numerical reference cases come from [NASA CARA Analysis Tools](https://github.com/nasa/CARA_Analysis_Tools/tree/4d1d54e69f8c425084c6b9dba0ff76ed9201badd). The local globe texture is [NASA Blue Marble via WorldWind](https://github.com/NASAWorldWind/WebWorldWind/blob/develop/images/BMNG_world.topo.bathy.200405.3.2048x1024.jpg).
