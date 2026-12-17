# Can an early encounter report predict the final high-risk flag?

This auxiliary study uses the [ESA Collision Avoidance Challenge](https://kelvins.esa.int/collision-avoidance-challenge/challenge/) [training data](https://doi.org/10.5281/zenodo.4463683). The target is a later risk estimate produced for the same conjunction. There are no observed collision outcomes here. These data have no ID linkage to the TLE experiments and cannot validate the trajectory models.

## Design

Of 13,154 events, 8,287 had at least one message two days or more before closest approach and a final pre-approach message less than one day before it. Negative lead times were dropped. The input uses the latest message at least two days before closest approach. It includes estimated risk, maximum risk estimate, separation, speed, Mahalanobis distance, directional uncertainties, observation counts, lead time, historical message count and change in risk since the earliest available message. Neither the mission identifier nor the event identifier enters the model.

We use the [challenge threshold](https://live.kelvins.esa.int/collision-avoidance-challenge/scoring/) of one in a million, corresponding to log10 risk at least −6. We evaluate classification and ranking only. The official challenge's composite score and hidden test set are outside this study. Of 8,287 eligible events, 67 (0.81%) had a final high-risk estimate.

We held out whole missions in five grouped folds. Within each training partition we chose thresholds maximizing F2 on four inner mission-held-out folds. Logistic regression uses training-only median imputation, standardization and balanced class weights. The histogram gradient booster uses 80 iterations with seven leaves and no early stopping. We additionally report the direct rule applying the −6 threshold to the last early estimate. F2 gives recall greater weight than precision. Average precision (AP) measures ranking across thresholds.

## Results on held-out missions

| Method | AP | F2 | True positives | False positives | Misses |
|---|---:|---:|---:|---:|---:|
| Latest estimate with original threshold | 0.183 | 0.417 | 48 | 260 | 19 |
| Latest estimate with training-selected threshold | 0.183 | 0.369 | 41 | 247 | 26 |
| Logistic regression | 0.154 | 0.379 | 43 | 256 | 24 |
| Histogram boosting | 0.237 | 0.371 | 41 | 243 | 26 |

Boosting ranked final high-risk estimates better overall and improved AP in three of five folds. With the fitted thresholds it missed seven more positives than the original rule. One fold contained just two positives and both learned classifiers missed both. Pooled scores combine different fitted models. The tiny positive count and between-mission differences limit generalization. No operating threshold is recommended.

Run **python -m research.risk_study** in the configured environment. Each outer fold has a separate prediction checkpoint. [Summary](results/esa-risk-v1/summary.csv) · [By fold](results/esa-risk-v1/by-fold.csv) · Event labels and predictions (local) · [Manifest](results/esa-risk-v1/manifest.json)
