# Odyssey · Local simulator guide

[Open Odyssey](http://127.0.0.1:8765/) when the server is running. The satellite lab works offline. Live Earth needs internet access for its first catalogue and subsequent refreshes.

![Odyssey displaying development trajectories](examples/orbit_lab/odyssey.png)

## Fresh clone

On Windows, install Git and 64-bit Python 3.11. Run these commands in PowerShell from the directory where you want the project. You can skip the first two lines if you already have the latest main branch open at the repository root.

```powershell
git clone https://github.com/AyushZero/orbital-debris-forecasting.git
Set-Location orbital-debris-forecasting
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-research.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q tests
.\.venv\Scripts\python.exe -m research.replay_p3
.\.venv\Scripts\python.exe -m orbital_lab.server
```

The [development replay](examples/p3/README.md) checks all nine comparisons. A False gate means the candidate missed its scientific acceptance criteria. Select tracked mode and Exposure to compare 30, 90 and 180 days. Portable histories are artificial and survival weighting requires the aligned local archive.

Leave that terminal open. The first run compiles numerical routines and can take longer than subsequent launches. After setup, only the last line is needed. Use Ctrl+C to stop. For a quick check, pick **SAT-002**, click **Breakup**, then **Restore parent** and **Collision**. The inset should show fragments spreading in both runs.

To check **Live Earth**, open it while connected to the internet. Search for `25544`, pause the clock and trigger **Breakup**. Restore the parent, choose another satellite under **Hypothetical impactor**, then click **Collision**. The first launch fetches public elements from CelesTrak. No Space-Track account, private archives, Node.js or training run is needed. If the feed is unavailable, the satellite lab still works. Requests are rate limited, so allow two hours after a failed fetch before retrying.

On other platforms, or to verify the research comparison and simulator tests, run the following from the repository root in an activated Python 3.11 environment.

```sh
python -m pip install -r requirements-research.txt
python -m research.replay_attribution
python -m pytest -q tests/test_orbital_lab.py tests/test_odyssey_contacts.py tests/test_live_earth.py
python -m orbital_lab.server
```

**Satellites** opens first and uses numerical J2 and drag propagation. To run the trained research candidate, choose **Tracked cloud → Shared Neural ODE**. Without the local synchronization archive, that mode shows **ARTIFICIAL** tracking histories derived from the artificial sequence in examples/orbit.json. Each population selects a different seeded demonstration and its corresponding trained fold. The displayed trajectories and passes in this mode are invented software fixtures. The Models table still gives the original development medians from the exported paired errors. The JSON export marks these fixtures with `artificial: true`. Replay settings in the same data mode.

The breakup and controlled encounter use the same numerical models in both installations. The portable copy includes the sampled log-density profile and aggregate spread targets. [Integration evidence](examples/orbit_lab/) records the original archive-backed run. Reproducing the tracked trajectories and the full validation command requires separately authorized local archives. No validation event is required to run the simulator.

## Assess a new observation

Choose **Add / update** for manual entry or **Import data** for a file. The example picker uses the same assessment path. For a first run try [independent arrival](orbital_lab/web/demos/arrival.json), [changed orbit](orbital_lab/web/demos/shift.json) and [entry sensitivity](orbital_lab/web/demos/descent.json). All three contain invented inputs and run offline. **Save JSON** saves the scenario. **Inspect results → Export assessment** includes the scope, assumptions and snapshot key for an imported run. Replaying a live run requires the corresponding cached catalogue.

- **Independent arrival** needs no target. Enter a UTC epoch ending in Z, Earth-centred TEME position in km and velocity in km/s, body mass in kg, cross section in m² and effective radius in m. Choose a screen distance and forecast window. **Add** uses the same state workflow for a new body. A sampled miss or an empty list cannot establish safety.
- **Replace an existing state** uses the file ID or numeric catalogue ID. In Live Earth select a satellite first to prefill its estimated state at the paused clock. Change the state and supply physical inputs. The original trajectory stays visible as a dashed reference and is excluded from contact decisions. The catalogue on disk stays unchanged.
- **Release** from a selected live satellite with Custom event or use **Import data → Directed release template**. The template takes the selected ID and clock. Replace the illustrative mass, radius, energy budget, ejected mass, axis, cone half-angle and remnant area-to-mass ratio in m²/kg. Apply the edited JSON before running. An odyssey/2 live release accepts directed, detach or breakup. For detach replace direction and cone with velocity in m/s, radius_m and area_m2. Omit release for breakup. Frame rtn uses instantaneous radial, transverse and normal axes. Inertial uses the scene axes.
- **Scope** defaults to file-only for embedded populations. Selecting Live Earth adds active records from the pinned or available snapshot within eight days of its fetch time. Enter assumed neighbour masses and radii. Check the fetch time, unavailable records and partial arcs. Live Earth is a propagated catalogue estimate. It cannot identify an unobserved object or manoeuvre. Supply only data permitted on the server you use.

### Accepted observation files

Use UTF-8 text under 60,000 bytes and an encoded request under 64 KiB. The importer supports these restricted profiles.

| Input | Interpretation |
|---|---|
| Odyssey JSON | odyssey/1 uses the satellite and event schema below. odyssey/2 uses the state and release examples above. |
| State CSV | Header `epoch_utc,x_km,y_km,z_km,vx_km_s,vy_km_s,vz_km_s`. Use UTC ending in Z and TEME axes. |
| TLE or OMM | One checksummed TLE pair or one compatible SGP4 [GP record](https://celestrak.org/NORAD/elements/index.php) in JSON, CSV or OMM KVN. SGP4 gives the state at the element epoch, then numerical propagation takes over. Check identity, mass, radius and area before running. |
| OEM KVN | One Earth TEME UTC segment with position and velocity, without covariance. Multi-row CSV and OEM use 2–360 uniformly spaced samples 1–120 s apart. Only the supplied interval is screened for that trajectory. |
| CDM KVN | Review the two object designators, UTC TCA and reported miss distance in metres. No impact simulation, covariance ingestion or probability calculation from a CDM. |

### Full run map

Choose **Full run map** below **Inspect results** to pause playback and see all segments together. The map projects each playback trajectory onto a rotating Earth. Bright tracks mark the initial reference and collision participants. S marks the start, numbered circles show simulated contacts and E identifies one valid final position if available. A crossing on this projection alone does not imply an impact. Without an absolute epoch, longitude is illustrative.

Hover over a marker or track, tap a crowded location to list nearby events, or search the side panel by ID. Select a legend item to hide or restore that event type. Purple points show close approaches and yellow points indicate downward crossings at 120 km. These are not predicted landing sites. Catalogue records outside the playback subset can have a pass marker without an orbit line. Zoom up to 64 times with the wheel, pinch or + and -. Drag to pan. Select a list item to centre it when zoomed in. Keyboard controls on the map include +, -, arrow keys and 0. **Fit world** resets the view. **Save map PNG** captures the current viewport and visible layers. **Inspect results** returns to the assessment without advancing playback.

### Interpreting results

Select **Inspect results** to search passes, jump to a time or contact generation, compare updated positions and review entry cases. Orange points indicate closest approaches at different times. The catalogue summary retains the closest modeled pass per satellite per segment, including IDs outside the playback subset. The event budget is four contacts and up to 256 active bodies. A stopped chain is unresolved. The optional one-axis perturbations measure sensitivity. They do not provide calibrated probabilities.

Only confirmed descending numerical arcs with an Earth clock enter the 120 km list, capped at 128. For the first four, Odyssey continues a hypothetical intact body up to one hour with 0.75×, 1× and 1.25× drag, a fixed reference atmosphere and a rotating spherical Earth. The map shows the nominal track and conditional endpoints. Skip-outs and timeouts have no endpoint. No ablation, survival, lift, winds, terrain, impact probability or casualty prediction is available. See [ESA re-entry safety](https://technology.esa.int/page/re-entry-safety) for the broader assessment problem.

## Demonstrations from a file

Open **Import data** above Selected object. Pick a built-in example or drop in an edited JSON file. Use **Inspect or edit input JSON**, then **Run assessment**. **Restart** returns to the original initial conditions even after impacts. **Satellites only** leaves out the scripted event so you can try the existing event buttons. Return to **Satellite lab** to restore the regular fleet controls.

For a presentation, run [Incoming meteoroid](orbital_lab/web/demos/entry.json) first. Both objects start in the relative view. Contact occurs about four seconds later. Replay [Meteoroid near miss](orbital_lab/web/demos/flyby.json) with the same inputs except for a 0.1 km normal offset. Inspect **Passes** to see the roughly 100 m miss. These are controlled examples. No real orbit feeds, historical data, network access or training are needed after installation.

Other examples include a [detached solar panel](orbital_lab/web/demos/panel.json), a [directional partial breakup](orbital_lab/web/demos/cone.json) and a [satellite given by a Cartesian state](orbital_lab/web/demos/orbit.json).

### Fuel tank explosion and two subsequent impacts

Open **Import data**, select **Fuel tank explosion · cascade** and run the assessment. The [editable file](orbital_lab/web/demos/tank.json) contains three fictional orbits, a seed and a directed release. The fuel tank failure is the assumed cause. The simulation begins at ejection and does not calculate pressure vessel failure, combustion, or material strength. The large component is a sampled fragment with assumed properties.

| Elapsed time | What to watch |
|---|---|
| Start | Aster-1 releases a debris cloud at 255 km. Follow F-015, about 97 kg. |
| 3 min | F-015 hits Birch-2 at about 2.42 km/s. A new cloud forms and playback follows G1-F-006, about 17 kg. |
| About 9 min | Original fragments start crossing 120 km. Check Event log or Inspect results for times. |
| 18 min | G1-F-006 hits Cedar-3 at about 581 km altitude, producing another breakup. |

The orbits were constructed around crossings of two propagated fragment paths. Each impact requires swept-sphere contact. To try a near miss, add 0.1 km to the first position component of Birch-2 in the JSON editor and apply it. Both impacts disappear. Changing only Cedar-3 by the same amount leaves the first impact. The example demonstrates how a chain can unfold under selected inputs. It cannot establish the likelihood of a cascade or debris survival to the ground.

### Make another demonstration

1. Select a similar case and choose **Save JSON**. This saves editable input data. The main **Export JSON** button saves the much larger simulation result.
2. Edit the template in a text editor, give it a distinct title and save as UTF-8 JSON. Upload it through **Import data**. Uploaded cases remain available in that tab until reload. Keep the files for future sessions. Non-scenario formats are sent to the simulator for parsing on selection. Running an assessment sends the edited document. Use only demonstrator data.
3. Keep `format` equal to `odyssey/1`. Enter a UTC epoch such as `2027-01-01T00:00:00Z`. All bodies share that epoch. If present, the event starts then. For a later release, load the satellites only and use Custom event.
4. Add one to eight satellites. Use a unique ID starting with a letter, then letters, numbers, hyphens or underscores, up to 24 characters. Supply mass in kg (50 to 50000), radius in m, area in m² and **one** of the following orbit descriptions.
   - A `circular` object uses altitude in km, inclination, ascending node longitude and phase in degrees. Phase is measured from the ascending node along the orbit.
   - `position_km` and `velocity_km_s` use three Earth-centred inertial components each. Use a bound orbit. This format does not accept TLE text or geodetic coordinates.
5. Set the event target to an existing ID. Incoming `position` is in km. Event `velocity` is in **m/s**. The incoming frame is either `rtn` for offsets from the target or `inertial` for absolute XYZ. Detachment and forced collision velocities are always increments relative to the parent, expressed in the chosen axes. The directed example uses an axis and a cone half-angle. Omit the event for orbit playback.
6. A fixed seed repeats the sampled release. The optional `auto` switch enables contact resolution, `screen_km` controls close-pass reporting and `hours` can be 1 to 24. Keep the uploaded file below 60,000 bytes and each encoded request below 64 KiB. Examples use assumed physical properties and fixed atmosphere for teaching. The date sets the clock and Earth rotation, not historical space weather.

## Custom event and Compare paths

Pause a scene, select an object, then choose **Custom event**. The selection is the reference for an incoming trajectory or the parent of a release. Set target mass, fragment cap, energy budget, screening distance, seed and atmospheric multiplier in the existing event controls. For a forced vector impact the editor overrides impactor mass and energy cap. Keep the original **Breakup** and **Collision** shortcuts for an isotropic explosion or an immediate forced collision.

The editor uses seconds from scene start. Tracked and Live Earth scenes also accept UTC. Live Earth accepts offsets up to 48 hours either side of the view start, subject to snapshot validity. This propagates the same catalogue. It does not retrieve historical data or predict manoeuvres.

| Operation | Inputs and interpretation |
|---|---|
| Incoming object | Give a single state at the chosen epoch. Inertial XYZ uses absolute Earth-centred km and m/s in the scene frame (TEME for catalogue scenes). Convert exported km/s to m/s first. RTN uses offsets from the selected body in km and inertial velocity differences in m/s. |
| Component detachment | Set component mass, cross section, hard radius and velocity increment relative to the pre-release parent. The residual parent recoils. If separation plus recoil exceeds the budget, the run is rejected. |
| Directional explosion | Set an ejecta mass ceiling, axis and cone half-angle. Directions are uniform in solid angle. Sampled mass can be below the ceiling. The survivor retains the remaining mass. Both kicks and recoil scale together if energy-limited. |
| Forced impact | Supply relative velocity components in m/s. This assumes co-location and supersedes the partner selector. Use Incoming object to allow a miss. |

R points outwards, N follows orbital angular momentum and T is N cross R. These are instantaneous axes. Velocity differences are not derivatives in a rotating frame. Hard radius governs contact. Cross section divided by mass governs drag. The incoming model is a near-Earth point mass with fixed drag assumptions. It has no ablation, structural failure, material response or atmospheric flight below 120 km. Optional uncertainty offsets perturb each specified axis separately and show maximum displacement before contact. They do not estimate collision probability.

**Passes** lists close approaches. **Contact timeline** appears for resolved contacts and opens each resulting cloud. The JSON export includes contact times from run start, inertial centre positions, relative speeds and regimes. Each generation screens the eligible catalogue. Up to 48 neighbours enter playback, with earliest predicted contacts taking priority. Tracked history scenarios screen only. A missing contact does not establish safety.

**Compare paths** continues the selected state numerically. Live Earth adds SGP4. Tracked cloud adds the shared Neural ODE, regression, fitted physics and SGP4 on their original history clocks. Differences at the start are possible. For tracked and fleet views, surrounding orbits are held fixed when counting passes. Live comparison does not rerun catalogue screening. Select an engine to follow it on the globe or export all eligible paths. Use the parent engine selector in a tracked custom event to change the background as well. A single state cannot supply a learned history.

## Optional browser verification from a fresh clone

Keep the server running and open a second PowerShell at the repository root. With Chrome and Node.js 24 installed, run the following. Only the hosted commands need Streamlit. Local Live Earth needs a working CelesTrak connection or a valid cache.

```powershell
npm install --prefix .repro-ui --no-save playwright-core@1.62.1
$env:NODE_PATH = (Resolve-Path .repro-ui\node_modules).Path
.\.venv\Scripts\python.exe -m orbital_lab.offline_browser
node deploy/odyssey/bridge_test.cjs
node orbital_lab/exposure_browser_test.cjs 8765 portable
node orbital_lab/browser_test.cjs 8765
node orbital_lab/live_browser_test.cjs 8765
node deploy/odyssey/check.cjs hosted camera
node deploy/odyssey/check.cjs hosted operations
node deploy/odyssey/check.cjs hosted demo
node deploy/odyssey/check.cjs hosted custom
node deploy/odyssey/check.cjs hosted portable
node deploy/odyssey/check.cjs hosted lab
node deploy/odyssey/check.cjs hosted live
```

The hosted checks exercise the deployed service. Run them sequentially and inspect the Live Earth timestamp and backup label before interpreting simulated positions. The portable tests use exported weights and artificial prefixes. Local archive-dependent tests skip on a clean clone.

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

Hover over an orange timeline tick or focus it with Tab to see the two objects, segment time, separation, relative speed and UTC when available. Select the tick to pause and inspect the pair. Numbered markers group nearby passes. Hover or focus to see the list, scroll longer groups and select the marker repeatedly to cycle through the passes. The timeline marks up to 30 passes per segment. Use Passes for the longer list. A close approach alone does not establish contact.

**Event log** above the timeline shows the latest activity. Expand it to see the most recent 200 events up to the playhead, newest first. Times accumulate from the start of the run across collision generations. Scrubbing back hides later events. A trajectory becoming unavailable does not establish atmospheric entry.

The dotted globe uses Natural Earth 110m land outlines from the supplied Odyssey.html. Drag or pinch to navigate. Map toggles the photographic globe. Follow keeps the selected trajectory in view. **Focus** pins a 3D camera to the selected object. Drag around the target and use the wheel, pinch or + and - to change camera distance. Select another object to retarget. The camera readout is simulated range, not orbit accuracy or the size of a spacecraft. **Relative** opens the separate separation grid. Free globe zoom goes up to 64 times the starting scale. Reset camera restores the global view. The console scrolls independently on desktop and moves beneath the globe on narrow screens. Scroll to Analysis for model comparisons and close approaches.

The displayed inclination, eccentricity and period are instantaneous two-body estimates derived from the interpolated state. The gravity readout is the central term. Exited counts objects outside model validity at the current time. Pairs counts screened approaches over the entire displayed window.

## Live Earth

The seeded fleet plays at 10× and loops its finite scenario. **Live Earth** starts at UTC and rolls through 30-minute SGP4 windows. Use 10× or 60× for more visible motion. Pause, scrub or change speed to explore simulated time. **Now** returns to UTC. **Trails** controls the faint context orbits and the brighter selected path.

Click a visible satellite or search by name or NORAD ID. The menu shows the first 150 matches plus the selection. Search covers all eligible active records. Positions are TEME estimates from [CelesTrak GP elements](https://celestrak.org/NORAD/documentation/gp-data-formats.php). Check the selected element age as well as the download time. The India filter uses the SATCAT owner field when available. The local cache in `results/odyssey-live` limits GP requests to once per two hours and rejects snapshots older than six days for new windows. Coverage excludes protected launches and unsupported records.

**Breakup** starts a hypothetical cloud at the selected time. For **Collision**, choose a synthetic projectile or a satellite from the nearby list. The list refreshes when opened with a pointer. The forced scenario moves the partner to the target while preserving its estimated velocity. Check the displayed separation and set the assumed impactor and target masses. Restore the parent to return to the pre-event view.

The server evaluates SGP4 at the event time and propagates the sampled debris with J2 and drag. Treat high-altitude releases as illustrative. The initial cloud is screened against the remaining eligible population. Up to 48 neighbors, prioritizing close approaches, continue on SGP4 in playback. **Surrounding satellites** controls assumed mass, radius and automatic resolution for the scenario. Existing overlaps and pairs of catalogue satellites cannot trigger a new catalogue impact on their own. Later generations screen the same snapshot again after removing consumed catalogue IDs. These experiments provide no operational warning or calibrated probability.

## Automatic contact and subsequent clouds

In **Satellites**, choose **Play two-stage collision test** under Scenarios. The first two simulated satellites are aimed at a crossing near 120 seconds. A third satellite is deliberately aimed at one of the first cloud's sampled fragments about 300 seconds later. The geometry is constructed backwards and propagated forwards. Both contacts must pass the same numerical contact check as any other pair. To test a miss, select **50 m near miss** with the default 0.5 m radius per body. It appears in Passes with a sufficiently wide screen and produces no new cloud.

**Auto-resolve** is on by default for the controlled fleet. Set mass, hard-body radius, sample cap and ejection energy under **Automatic contact assumptions**. The fleet uses an effective drag area-to-mass ratio of 0.01 m²/kg independently of the assumed contact radius. The screen distance controls alerts. Only the sum of modeled radii determines physical contact. Choose **Screen only** to disable automatic resolution. The tracked catalogue and probability demonstration have no automatic destruction because the individual physical inputs are unavailable.

Odyssey searches the swept cubic Hermite segments using a Bézier bounding box, stationary distances and a bracketed first-entry time. The two parents are removed, the next sampled packet is released at the center of mass and the remaining numerical trajectories continue. Child radii use an equal-area disk approximation. Members of the same packet are excluded from mutual contact for 600 seconds after birth. They can hit other objects during that interval. The resulting timeline contains up to four automatic impacts and 256 active bodies. An unresolved contact at the limit halts the segment. Contacts involving omitted debris, unmodeled earlier exits, or siblings during that exclusion can be missed. This is a finite simulated scenario with idealized hard bodies.

Playback automatically enters the next segment at contact and resets its local clock. **Jump to contact** skips ahead. **Restore initial scene** returns to the original fleet. The root JSON contains nested `next` segments. Each segment has its own body indices, local seconds and optional shorter `last_step`. Replay using the root config. A child config only describes that segment.

## Trigger an event

Select a visible body or its ID and set the assumed target mass. **Breakup** models an explosion. **Collision** injects an equal-speed projectile at the specified velocity angle toward the orbit normal. The tracked predictor supplies the starting state in Tracked cloud. The manual event represents a hypothetical disruption. The Breakup lab remains a separate fixed-count experiment.

The default yield estimate differences the cumulative laws at 0.11 m and 2 m. The explosion model uses a length exponent of −1.6 and user-specified scale S. The impact model uses −1.71 with catastrophic and partial regimes separated at 40 J/g of target mass. Partial impacts use projectile mass times squared relative speed in km/s as the empirical effective mass. See [NASA Orbital Debris Quarterly News 15(4), p. 5](https://orbitaldebris.jsc.nasa.gov/newsletter/pdfs/odqnv15i4.pdf#page=5) and [NASA collision model overview](https://ntrs.nasa.gov/api/citations/20120003286/downloads/20120003286.pdf#page=31). The log-speed distributions have distinct slopes and offsets for explosions and impacts, as summarized in [equations 2.55–2.57](https://kth.diva-portal.org/smash/get/diva2%3A1807713/FULLTEXT01.pdf#page=38).

The empirical estimate is rounded and capped for display. Under **Release & screening settings**, the fixed-sample option replaces that count rule. Mass rejection can further reduce the sample. The modeled packet has zero net relative momentum, with unresolved mass moving at the center velocity. Partial impacts retain a bulk remnant. A sample of zero resolved fragments can leave only the remnant. The ejection budget cannot exceed the available relative kinetic energy for an impact. These constraints and the cap change the sampled distribution. This implementation does not reconstruct a true fragment inventory.

The server computes the window on demand. Playback starts at 60× by default. Choose 1× for wall-clock speed. The inset follows relative displacement with an adaptive scale. **Relative** enlarges it. **Replay event** rewinds and **Restore parent** returns to the source. Export before restoring.

## Learned follow-up

Choose a new fragment and select **Neural forecast · days 8–9**. The isolated extension generates eight trailing six-hour arcs ending on days 1–8 using the fragment's J2 and drag model. Each arc provides 25 simulated positions. A numerical WGS72 fit estimates mean elements and B* from each past arc. Fits with RMS above 2 km, bound hits, inadequate history and failed trajectories are rejected. This is a software quality guard, not an empirical tracking accuracy threshold. A fragment consumed by a scheduled later contact cannot be extended.

The model uses only those eight fits. Tracked sources retain their event-excluded fold. Controlled sources average parameters across the three development folds. The panel flags inputs clipped at four training standard deviations. **Play forecast on globe** compares one-minute paths over day nine. Use the ID selector for the shared Neural ODE, matched regression, fitted physics, SGP4 or the numerical reference. **Return to cloud** restores the original clock. Synthetic fits and a common numerical reference support software and sensitivity checks only. The day-nine experiment never drives physical contact decisions.

## Other workflows

1. **Tracked cloud.** Choose a development parent and a model. Start day is relative to the common issue time, event day 120 in archive mode or the final artificial epoch in portable mode. Press Run simulation. Drag the globe to rotate, scroll to zoom, select an object and scrub time. Use Relative for relative positions. The active count excludes invalid states. An exit does not confirm reentry.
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
- The synthetic packet samples 0.11–2 m characteristic lengths, effective area-to-mass ratios and conditional speeds. It rejects overweight draws, leaves unresolved mass co-moving with the parent, subtracts the mass-weighted mean kick and limits relative kinetic energy. The fixed-count lab accepts a prescribed budget. Event modes additionally estimate the yield within the resolved size range. No mode infers a historical breakup epoch.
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
$env:NODE_PATH=(Resolve-Path results/integration-v1/browser/node_modules).Path
node orbital_lab/browser_test.cjs 8765
node orbital_lab/live_browser_test.cjs 8765
```

[Validation outputs](examples/orbit_lab/) · [Odyssey preview](examples/orbit_lab/odyssey.png) · [Source](orbital_lab/)

## Methods and assets

The release priors adapt [Johnson et al., EVOLVE 4.0](https://doi.org/10.1016/S0273-1177(01)00423-9) and the [published spacecraft A/m mixture](https://amostech.com/TechnicalPapers/2008/Orbital_Debris/Stansbery.pdf). The distinction between [conjunction screening](https://www.nasa.gov/cara/step-1-conjunction-event-prediction/) and [risk assessment](https://www.nasa.gov/cara/step-2-close-approach-risk-assessment/) follows NASA CARA guidance. The numerical reference cases come from [NASA CARA Analysis Tools](https://github.com/nasa/CARA_Analysis_Tools/tree/4d1d54e69f8c425084c6b9dba0ff76ed9201badd). The local globe texture is [NASA Blue Marble via WorldWind](https://github.com/NASAWorldWind/WebWorldWind/blob/develop/images/BMNG_world.topo.bathy.200405.3.2048x1024.jpg).
