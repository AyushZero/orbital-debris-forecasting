# What transferred to additional debris groups?

See [H06 selection and NASA event sources](CONFIRM_PROTOCOL.md), [the separate B-star plan](BSTAR_PLAN.md), [primary audit](results/confirm-v1/primary.csv) and [reserved-group audit](results/confirm-v1/reserved.csv). We retained 8,160 matched forecasts from 1,140 distinct catalogue IDs across four groups. The windows overlap in time across groups. The nine per-group forecasts are repeated measurements, not nine independent events. These are mature tracked fragments selected by launch and name, with no direct test of newly created or uncatalogued debris.

![Position and coverage by launch group](results/confirm-v1/transfer.png)

## Main findings

The table compares median 30-day position discrepancies in kilometres. The no-ML policy was computed **after** reviewing results. It retains the same gate but restricts candidates to raw SGP4, median B-star phase and consensus. It can choose a different method than the full policy even when the latter chooses raw SGP4 only occasionally.

| Group | Pairs / IDs | SGP4 | Median B-star phase | Full adaptive | No ML | Full vs raw |
|---|---:|---:|---:|---:|---:|---:|
| NOAA 16 | 3,384 / 447 | 356.32 | 292.74 | 314.69 | 307.51 | −11.7% |
| Cosmos 1275 | 2,678 / 376 | 102.01 | 104.49 | 111.73 | 106.87 | +9.5% |
| Fregat | 703 / 112 | 2,938.28 | 3,035.92 | 2,936.36 | 2,936.36 | −0.07% |
| DMSP F13 | 1,395 / 205 | 427.22 | 367.49 | 373.34 | 353.38 | −12.6% |

The full selector used learned position adjustments in six of 36 windows. It worsened discrepancies by over 100 km for 672 NOAA, 74 Cosmos, 50 Fregat and 267 DMSP forecasts. The median of each fragment's median paired change was zero in every group. See [gate diagnostics](results/confirm-v1/gate.csv) and [individual window decisions](results/confirm-v1/windows.csv).

For raw SGP4 error radii, the following table shows mean 0.90 quantile loss in km, where smaller is better. Coverage applies only to the frozen enhanced model. High coverage can arise from unnecessarily large radii. The nominal target is 90%.

| Group | Constant | Frozen enhanced | History only | Absolute B-star only | Altitude only | Frozen coverage |
|---|---:|---:|---:|---:|---:|---:|
| NOAA 16 | 261.03 | 237.22 | 229.20 | 352.95 | 621.20 | 95.3% |
| Cosmos 1275 | 208.80 | 114.46 | 108.15 | 155.95 | 1,060.25 | 97.6% |
| Fregat | 3,044.38 | 1,466.27 | 1,477.07 | 919.39 | 1,047.65 | 69.4% |
| DMSP F13 | 428.83 | 296.03 | 293.04 | 395.59 | 576.17 | 94.8% |

The simpler history tree includes B-star by design. It had lower loss than the enhanced tree in three groups. Fregat is the clearest failure of nominal calibration. None of its nine frozen-model windows reached 90%. The localized scaling rule raised pooled Fregat coverage to 86.8% while lowering its loss to 946.42 km. On NOAA 16 local scaling reduced coverage to 81.9%. A single universal calibration rule needs further evidence.

## B-star and ML

Two separate questions used DMSP F13. For [priority ranking](results/confirm-v1/dmsp13/evaluation/ranking.csv), high absolute B-star and high learned radius got equal weight through ranks within each window. For [radius estimation](results/confirm-v1/dmsp13/blend/summary.csv), we combined the frozen and B-star-only scales geometrically, then calibrated on the original 592 pairs. We did not change either trained tree.

| Review priority | Observed extremes found / 144 | Unknown outcomes / 167 selections |
|---|---:|---:|
| Absolute B-star | 98 | 34 |
| Lowest altitude | 94 | 23 |
| Equal rank blend | 93 | 29 |
| Frozen ML | 82 | 25 |
| History ML | 79 | 21 |

For DMSP, ranking exactly at origin + 30 days used 1,630 valid predictions. Of these, 235 lacked a scored outcome. Two additional histories failed issuance. Ranking strictly followed the ceiling of 10% per window. Missing labels can change which method appears strongest. The blended radius covered 97.1% of observed errors with median radius 2,377 km and loss 302.64 km. It improved on the one-feature model's 395.59 km but missed the enhanced model's 296.03 km. Neither blend beat its strongest component on its stated objective.

## Files and recovery

All source archives needed for this stage were already local. [Extraction counts](results/confirm-v1/prepared.json) record 142,735 duplicate ID–epoch records. The [coverage audit](results/confirm-v1/coverage.csv) verifies at least 208 days between calibration and first origins. Each group's evaluation folder includes coverage.csv, metrics.csv, intervals.csv, ranking.csv, predictions.csv and a folder per scheduled day with ranks, exclusions, decisions and scores.

| Group | Coverage | Position | Radii | Priority |
|---|---|---|---|---|
| NOAA 16 | [coverage](results/confirm-v1/noaa16/evaluation/coverage.csv) | [metrics](results/confirm-v1/noaa16/evaluation/metrics.csv) | [intervals](results/confirm-v1/noaa16/evaluation/intervals.csv) | [ranking](results/confirm-v1/noaa16/evaluation/ranking.csv) |
| Cosmos 1275 | [coverage](results/confirm-v1/cosmos1275/evaluation/coverage.csv) | [metrics](results/confirm-v1/cosmos1275/evaluation/metrics.csv) | [intervals](results/confirm-v1/cosmos1275/evaluation/intervals.csv) | [ranking](results/confirm-v1/cosmos1275/evaluation/ranking.csv) |
| Fregat | [coverage](results/confirm-v1/fregat/evaluation/coverage.csv) | [metrics](results/confirm-v1/fregat/evaluation/metrics.csv) | [intervals](results/confirm-v1/fregat/evaluation/intervals.csv) | [ranking](results/confirm-v1/fregat/evaluation/ranking.csv) |
| DMSP F13 | [coverage](results/confirm-v1/dmsp13/evaluation/coverage.csv) | [metrics](results/confirm-v1/dmsp13/evaluation/metrics.csv) | [intervals](results/confirm-v1/dmsp13/evaluation/intervals.csv) | [ranking](results/confirm-v1/dmsp13/evaluation/ranking.csv) |

Use the original research environment and the completed [rolling study](ROLLING_RESULTS.md). Run from the workspace root. Each archive, group and completed scoring window has a receipt. An interrupted annual scan restarts that year. Completed years and window scores are reused. Stop at the first failing command. A changed fingerprint requires inspection and a new tag for changed experiments. Preserve all completed results.

~~~powershell
$env:PYTHONPATH='.deps'
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:MPLBACKEND='Agg'
python -m research.confirm_inventory
python -m research.confirm_times
python -m research.confirm_eval primary
python -m research.confirm_check primary
python -m research.confirm_blend
python -m research.confirm_check reserved
python -m research.confirm_report
python -m pytest -q tests
python -m research.verify_area2
~~~

No new download is needed for the results above. For a later calendar replication, a 2024 annual Space-Track TLE archive would extend the current series. A new calendar period with the same fragments would test time transfer. It would not by itself supply independent physical ground truth.

