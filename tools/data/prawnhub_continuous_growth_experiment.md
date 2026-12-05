# Continuous Growth Model Experiment v2

**Status: RESEARCH PIPELINE ONLY — no approved model, prediction, or harvest date is available.**

## Audited data

- Source: `tools\data\prawnhub_ml_training_dataset.csv` (6 actual sample-range observations).
- Recorded DOC values: 0, 7, 14, 21, 30, 45.
- The source lacks `culture_id`; its provenance documents one chronology, represented as `legacy_single_chronology` without claiming an independently verified culture identity.
- Each row contains observed min/max among five representative prawns. These are range endpoints, not means or individual weights.
- No event-matched sensor features are present. Firebase History is environmental telemetry and is not used as weight data.
- No actual harvest outcome labels are present in the model-training dataset.

## Candidate model assessment

- Logistic and Gompertz are implemented as independently fitted continuous functions for the two sample-range endpoints.
- The curve form assumes a monotone sigmoid approaching a finite positive asymptote; that biological assumption is not established for this stock or environment.
- Candidate fits are computed as diagnostics on the six real observations. Prediction eligibility separately requires at least five independent cultures, three events per culture, and fifteen measured range events; validation holds out whole cultures.
- Covariance and culture-held-out RMSE are reported as diagnostics; RMSE is not a calibrated individual prediction interval.
- Current result: `fit_performed=True`, `ready_for_prediction=False`.
- Candidate comparison (training residuals are descriptive, not validation):
- `{"gompertz": {"covariance_stable": true, "leave_one_culture_out_rmse_max_g": null, "leave_one_culture_out_rmse_min_g": null, "parameters_max": [1.5907376427364994, 0.09636604344992006, 19.37375568478306], "parameters_min": [1.2407315374013392, 0.11368314553432177, 20.343971462611485], "training_rmse_max_g": 0.07429346923565879, "training_rmse_min_g": 0.06722086312064311}, "logistic": {"covariance_stable": true, "leave_one_culture_out_rmse_max_g": null, "leave_one_culture_out_rmse_min_g": null, "parameters_max": [1.5000000000000506, 0.15577786010494812, 22.881612107296995], "parameters_min": [1.2000000000000002, 0.17237300284669033, 23.821225506893157], "training_rmse_max_g": 0.09859851878022675, "training_rmse_min_g": 0.08601000062396259}}`
- Need at least 5 independent cultures; found 1.
- Need at least 15 genuine sample-range events; found 6.
- Candidate comparison is experimental and does not establish biological validity.
- Predictions remain interpolation-only; extrapolation is withheld.
- Harvest timing requires actual harvest outcomes and is not inferred from curve fit.
- No separately reviewed and approved predictor artifact exists; passing data counts alone cannot enable predictions.

## DOC 49 and extrapolation

DOC 49 is accepted by the new research API as a valid non-negative integer, but no estimate is emitted: it is outside observed DOC 0–45. Neither logistic nor Gompertz extrapolation is supported by the current one-chronology dataset.
No value is clamped to DOC 45. The previous trusted Random Forest v1 and its manifest, hashes, and Android verifier remain untouched.

## Harvest prediction

No harvest date or days remaining is produced. The cited 15 g, 20–25 g, and 25–30 g references are classifications only; they are not training labels. A harvest model needs verified target-crossing weights and actual partial/final harvest dates/outcomes linked to independent culture cycles.

## Minimum next data

Collect at least five independent culture cycles with stable `culture_id`, at least three verified sample-range events per cycle (including events spanning the target DOC), sampling event IDs, Philippine timestamps, DOC, sample size, units, and provenance. Add actual individual weights only when each prawn is weighed. Link partial/final harvest date, harvest fraction, and measured size distribution to its culture. Event-match optional sensor data; never convert sensor readings into weight labels.

The five-cycle/three-event/15-range-event gates are engineering safeguards for culture-disjoint evaluation, not scientifically proven sufficiency thresholds.

## Versioning and integration

- Research model identity: `prawnhub-continuous-sample-range-growth` version `2.0.0-research`.
- Manifest: `tools\ml\artifacts\continuous_growth_v2_manifest.json`; dataset SHA-256: `48bb36886fd27d98b2adf549a8d2b47165f1c23c63bcdf6a11f1e4a6916d76b3`.
- Android diagnostics asset: `app\src\main\assets\ml\continuous_growth_v2_diagnostics.properties`; SHA-256: `b94bd19121eac0c9efeed2a4b839f468bed2093c332686ece0af65e2b51f2705` (pinned by the Android verifier).
- No trained artifact is provisioned because readiness fails. Android remains on the protected v1 endpoint model within its verified range and shows unavailable beyond it; harvest prediction remains unavailable.
- Firmware, controls, History, auth, Firebase rules/config, feeder/aerator, admin, reports, and unrelated Android features are untouched.
