# PrawnHub ML Phase 7 Completion Report

**Final readiness classification: Blocked by insufficient real farm data.** Engineering safeguards and the existing experimental endpoint experiment are implemented, but no trusted, culture-disjoint Growth model is eligible for display. No biological accuracy or farm-readiness claim is made.

## Existing components reused

- `tools/ml/endpoint_range_experiment.py` trains separate minimum and maximum endpoint candidates, orders their outputs, and evaluates them using leave-one-out and chronological folds.
- `tools/ml/assess_multiculture_readiness.py` and `train_multiculture_models.py` enforce culture-disjoint partitions and refuse future training when configured independent-culture/coverage requirements are not met.
- `tools/ml/validate_ml_observation_collection.py` requires provenance and separates range events from individual measurements. Sensor features require the exact sampling timestamp and `farm_sensor_timestamp_matched` provenance (`:112-115`).
- `tools/ml/inference_contract.py` checks request shape, units, DOC support, metadata identity, artifact location and digest, finite outputs, non-negative weights, and endpoint order.

## Farm data and feature definitions

The existing `tools/data/prawnhub_ml_training_dataset.csv` contains six weekly records at DOC 0, 7, 14, 21, 30, and 45. Each record is a five-prawn representative-sample event with only `minWeightG` and `maxWeightG`. The CSV marks the endpoints as farm manual range measurements, not means. The six records have one chronology and no independent `culture_id` values.

The feature used by the legacy endpoint experiment is `culture_day` (DOC). Targets remain separate: `min_weight_g` and `max_weight_g`. No midpoint target, individual weights, or repeated-individual assumption is used. No sensor data is attached: the legacy dataset has no event-matched sensor values. The collection validator only permits sensors when their timestamp exactly matches the sampling timestamp and provenance is recorded.

The user-provided pond context is recorded here without adding training rows: both systems began with 100 prawns, ran 48 days, and sampled five different prawns weekly for only minimum/maximum weights. Indoor mortality is an estimated 1–2 per week; traditional mortality is an estimated 3–5 per week. There are no traditional pond weight records, exact mortality counts, or cumulative survival observations. These estimates were not used as labels or to derive counts or rates.

Dataset SHA-256: `48bb36886fd27d98b2adf549a8d2b47165f1c23c63bcdf6a11f1e4a6916d76b3`.

## Existing experiment and evaluation

The endpoint artifact already exists at `tools/ml/artifacts/endpoint_experiment_models.joblib` (SHA-256 `32fdfad916580c4777c6fab45e120e1b6d79b22ecb218585b6d477262c773ed0`). It contains median, log-linear, and log-random-forest candidates. The recorded settings include Python 3.12.10, scikit-learn 1.6.1, and Random Forest seed 20261117. It has no explicit model ID/version or independently provisioned trust manifest. This task did not retrain or replace it.

The following endpoint errors are descriptive only, calculated from six same-culture events. LOO includes later observations in some training folds; chronological evaluation has only three predictions. Neither estimates independent-culture generalization.

| Candidate | LOO min MAE / RMSE (g) | LOO max MAE / RMSE (g) | Chronological min MAE / RMSE (g) | Chronological max MAE / RMSE (g) |
|---|---:|---:|---:|---:|
| Median baseline | 0.678217 / 0.709561 | 0.780667 / 0.814926 | 0.821667 / 0.850985 | 0.967500 / 0.988481 |
| Log-linear | 13.221194 / 31.970246 | 17.927706 / 43.356825 | 29.997881 / 45.683391 | 44.198004 / 62.798896 |
| Log-random-forest | 0.236049 / 0.334274 | 0.280362 / 0.375552 | 0.569312 / 0.570522 | 0.654228 / 0.657991 |

Against the median baseline in the three-point chronological split, the log-random-forest endpoint MAE differences are −0.252355 g (minimum) and −0.313272 g (maximum); RMSE differences are −0.280462 g and −0.330489 g, respectively. These tiny, non-independent results do not justify selecting or deploying that candidate. The existing report and metrics JSON preserve the other comparisons.

## Training and inference status

- No new training was run: the only existing endpoint dataset is six events from one culture, while the future multi-culture input directory and multi-culture artifact directory are absent. No synthetic or traditional pond observations were created.
- Genuine individual weights do not exist, so individual-weight prediction remains disabled.
- The Growth module now uses `UnavailableGrowthPredictionService` instead of showing the scalar midpoint-based DOC baseline as if it were the requested sample-range task. The existing card layout is unchanged; it reports that range prediction is unavailable because no trusted culture-disjoint endpoint model is configured. Its initial state is also set to unavailable before asynchronous data arrives.
- Python inference now also rejects negative predicted weights and has focused coverage for endpoint ordering. No Joblib artifact is loaded by Android. The current multi-culture Python trust allowlist is empty by default, so its inference contract does not authorize an artifact for display.
- The legacy `predict_endpoint_range.py` CLI still loads a caller-selected Joblib file directly; it remains a trusted-local-experiment tool and is not the secure Android inference path.

## Changes made for Phase 7

- `GrowthActivity.java`: routes the existing prediction card through the fail-closed service and labels it as sample-range prediction; it does not show a scalar baseline as a range.
- `UnavailableGrowthPredictionService.java` and its test: state the specific culture-disjoint-model/data limitation.
- `tools/ml/inference_contract.py` and `test_inference_contract.py`: reject finite negative weights and verify negative endpoint/individual outputs and reversed endpoints are refused.
- The existing endpoint training dataset, artifacts, and report were preserved. No layout, Firebase, firmware, or unrelated Android screen was changed.

Files changed for this phase: `app/src/main/java/com/example/prawnhub_v2/GrowthActivity.java`, `app/src/main/java/com/example/prawnhub_v2/UnavailableGrowthPredictionService.java`, `app/src/test/java/com/example/prawnhub_v2/UnavailableGrowthPredictionServiceTest.java`, `tools/ml/inference_contract.py`, `tools/ml/test_inference_contract.py`, and `tools/data/prawnhub_ml_phase7_completion_report.md`.

## Verification

```text
python -m unittest tools/ml/test_inference_contract.py tools/ml/test_train_multiculture_models.py tools/ml/test_assess_multiculture_readiness.py tools/ml/test_validate_ml_observation_collection.py tools/ml/test_endpoint_range_experiment.py
Ran 32 tests in 28.940s — OK

$env:JAVA_HOME='C:\Program Files\Android\Android Studio\jbr'; .\gradlew.bat testDebugUnitTest
BUILD SUCCESSFUL; 43 unit tests, 0 failures/errors

git diff --check
Passed; Git emitted line-ending conversion notices for existing modified working files.
```

## Remaining limitations

Independent cultures, traditional pond endpoint weights, exact mortality logs, and timestamp-matched sensor observations are unavailable. The six-observation experiment cannot support meaningful independent validation. The legacy artifact lacks a provisioned model identity/version and trust anchor; the multi-culture trust allowlist is empty. A future eligible dataset, culture-disjoint evaluation, artifact approval, and independent domain review are required before any range prediction can be enabled in Growth.
