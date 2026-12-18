# Run the three S25 examples

Start with the [fresh clone instructions](README.md#quick-start-from-a-fresh-clone) for Windows, Linux or macOS. From the project root in PowerShell with Python 3.11, use an isolated environment. Installation needs package access. Once installed the examples run offline with only debris/, research/ and examples/. No catalogue login, manual data download, training, GPU or prior results required. Allow time for first-run Numba compilation and the nonlinear breakup fits.

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-research.txt
python -m pip check
python -m research.propagation examples/orbit.json --sensitivity 64
python -m research.breakup examples/release_observations.json --refine-outliers
python -m research.encounter examples/encounter.json
python -m pytest -q tests
~~~

Each research command emits JSON. These are three separate research examples with different data assumptions. A state prediction does not supply a measured covariance or a parent trajectory.

1. **Forecast.** [orbit.json](examples/orbit.json) has 12 artificial TLE pairs. Use matching checksummed 69-character lines for one object, at least three increasing epochs over at most 14 days, and increasing integer forecast days from 1 through 30. Weather is a simplified constant scenario with F10.7, Ap and eight Kp values. Historical studies used daily weather. The last epoch is the origin. Output is GCRS in m and m/s. The default coupled fit requires four observations spanning five days and a stable backward arc. Otherwise both forecasts use the original state and 0.08 m²/kg. Read fit, coupled_bounds_hit, domain_exit and unavailable_days. The example should fit successfully with area on its lower limit. Guarded S13 uses two trained models from [the exported bundle](examples/s13_inference.json). It regressed on S22. Omit --sensitivity for faster forecasts. With 64 draws expect day-30 along-track SD near 10.70 and 17.65 km. See [S25](S25_REVIEW.md).
2. **Breakup.** [release_observations.json](examples/release_observations.json) supplies a synthetic parent and tracks in inertial SI units. Expect release_seconds near 44.926, failed_fits zero and fallback false. The optional refinement assumes 10 m noise. See [S23](S23_RESULTS.md) for the exact input and counterexample.
3. **Encounter.** [encounter.json](examples/encounter.json) supplies two states and joint covariance. Expect tca_s near 103.25 and 6,019 contacts in 65,536 samples with the bundled seed. Try examples/encounter_edge.json for the plane warning. See [S24](S24_RESULTS.md). These results apply only to the specified synthetic inputs.

## Troubleshooting

- If PowerShell blocks activation, skip that line and use `.\.venv\Scripts\python.exe` in place of `python`. On Linux and macOS use `.venv/bin/python`.
- For missing imports, check `python --version` and `python -m pip check` in the same environment. Install requirements-research.txt, which includes the base requirements. Leave PYTHONPATH unset and run from the folder containing README.md.
- For a quick check run `python tools/check_s25.py` from the repository root. Add `--run` to recalculate all three examples in memory. This leaves the reference files intact.
- A first run can spend several minutes compiling numerical routines. If a package reports no matching distribution, check that your Python is 64-bit version 3.11. The release was exercised on Windows. Other platforms require compatible binary packages.

The earlier snapshot instructions below are for historical results. Reproducing archive experiments requires the original authorized data and upstream outputs. Preserve sealed directories.

## Working with the public snapshot

## Inspect results immediately

Start with the [project review](PROJECT_REPORT.md), [S13 results](S13_RESULTS.md) and [S14 results](S14_RESULTS.md). Selected tables are included. Full runs require local inputs and prior-stage artifacts. The historical calibration reader below covers the earlier H-series.

From the repository root, run `python tools/show_results.py` with Python 3.11. It uses only the standard library. It reads [H25 metrics](results/h25-v1/comparison.csv) and H26 availability counts for [2023](results/h26-v1/2023/counts.csv), [2024](results/h26-v1/2024/counts.csv) and [2025](results/h26-v1/2025/counts.csv). The latter count all valid brackets within 48 hours on either side. See H26_RESULTS.md for the completed 24-hour primary analysis.

| Question | Start here |
| --- | --- |
| What happened with the neural ODE and area encoder? | [Five seeds](SEED_AND_ENCODER_STUDY.md), [matched comparison](G_RESULTS.md) |
| Does ML improve SGP4? | [Theory and experiments](SGP4_STUDY.md), [rolling forecasts](ROLLING_RESULTS.md), [transfer](CONFIRM_RESULTS.md) |
| How reliable are the uncertainty estimates? | [Historical windows](CALENDAR_RESULTS.md), [H12 through H25 reports](README.md#new-experiments), [H25 intervals](results/h25-v1/intervals.csv) |
| What about conjunctions? | [Separate ESA study](RISK_STUDY.md) |
| What remains open? | [H26 design](H26_PROTOCOL.md), [task log](TASKS.md) |

The public results directory contains selected tables, figures and supporting receipts. Historical logs also refer to workstation-only files. The source archives, processed tracks, full run directories, fitted weights, private manuscript and planning documents stay local. Paper editing commands require that manuscript. The forecast demo and review notebook need generated inputs. The separate 2026 validation remains open.

## Reproduce experiments

The published tables are a snapshot. Some scripts check existing files to decide which work to skip. Create an isolated directory once with the command below. The copy excludes the snapshot. Resume interrupted work by returning to that directory with the environment activated. Keep the same code and inputs for each run.

```powershell
python tools/start_run.py
Set-Location runs/local
```

1. Follow [Space-Track](SPACE_TRACK.md) with your own account. Treat paths like `Z:\Major` in historical instructions as the current run directory. Skip assignments to `.deps` when using the virtual environment. Put `satcat.csv` and the original zipped annual files in `data/raw/space-track/`. The base pilot uses 2007–2010 and 2021–2022. The complete historical workspace also used 2018, 2019, 2023, 2024 and 2025. Files are named like `tle2025.txt.zip`. Catalogue revisions can change group membership.
2. Save [GFZ daily weather](https://kp.gfz.de/fileadmin/files_for_gfz_cms/Kp_ap_Ap_SN_F107_since_1932.txt) as `data/raw/gfz.txt`. See [input details and attribution](README.md#inputs). Record download dates and hashes. ESA inputs are separate and optional.
3. Run `python -m debris.import_spacetrack` for the base pilot. Inspect the membership review and audit before starting [pilot commands](README.md#pilot-commands-for-the-execution-agent). The importer prepares the tracks, so skip the manual CSV preparation route.
4. Follow the [reproduction checklist](RESEARCH_PROTOCOL.md#reproduction-checklist) and each study's protocol in sequence. Later studies require earlier generated panels and checkpoints. Run from the same directory throughout. Preserve receipts. A changed archive, platform or dependency can invalidate a historical hash.

Catalogue data courtesy of U.S. Space Command via [Space-Track.org](https://www.space-track.org/documentation). Results describe retrospective comparisons to catalogue fits. Do not use these outputs for operational conjunction decisions.
