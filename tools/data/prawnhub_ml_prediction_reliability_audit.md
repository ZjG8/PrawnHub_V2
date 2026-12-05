# PrawnHub ML Prediction Reliability and Robustness Audit

**Status: READ-ONLY AUDIT.** The inspected predictions are experimental and are not validated for farm, feeding, or harvest decisions. No source, test, dataset, model, Android, or Firebase files were changed, and no tests or predictions were run for this audit.

## Files inspected

- `tools/ml/endpoint_range_experiment.py`, `predict_endpoint_range.py`, `inference_contract.py`, `train_multiculture_models.py`, `assess_multiculture_readiness.py`.
- `tools/ml/test_endpoint_range_experiment.py`, `test_inference_contract.py`, `test_train_multiculture_models.py`, `test_assess_multiculture_readiness.py`.
- `app/src/main/java/com/example/prawnhub_v2/GrowthPredictionService.java`, `DocGrowthBaselinePredictionService.java`, and `GrowthActivity.java`.
- `app/src/main/res/layout/activity_growth.xml` and `app/src/test/java/com/example/prawnhub_v2/DocGrowthBaselinePredictionServiceTest.java`, `UnavailableGrowthPredictionServiceTest.java`.
- `tools/data/prawnhub_ml_inference_audit.md`, `prawnhub_ml_inference_design.md`, `prawnhub_ml_completion_plan.md`, `prawnhub_ml_experiment_report.md`, and `prawnhub_ml_behavior_diagnostic.md`.

## Verified protections

- The Android baseline rejects a null input and DOC outside 0–45 (`DocGrowthBaselinePredictionService.java:20-29`). Its public prediction input uses integer DOC, so fractional DOC cannot be passed through that API. `targetDays` and sensor history do not affect this DOC-only model (`GrowthPredictionService.java:10-20`, `DocGrowthBaselinePredictionService.java:20-39`).
- The current growth card labels the value “Experimental DOC Baseline (reference only)” and “not a prawn measurement”; its description separates it from measured ranges, individual weights, ML endpoint predictions, literature references, whole-pond estimates, and harvest recommendations (`GrowthActivity.java:32`, `DocGrowthBaselinePredictionService.java:14-18`, `activity_growth.xml:43-74`). Missing/inactive/harvested cultures and unavailable predictions have display handling (`GrowthActivity.java:31-32,39-40`).
- The local multi-culture inference contract requires exactly the workflow, non-negative whole-number DOC, and gram units (`inference_contract.py:21-26`); it checks the declared inclusive DOC range (`:53-55`), artifact directory containment (`:28-31,44`), a pinned digest before deserialization (`:47-50`), output cardinality/type/finiteness (`:60-62`), and endpoint ordering (`:65`). Its response explicitly disclaims biological accuracy and confidence intervals (`:14,67`).
- The legacy endpoint CLI rejects negative DOC and, by default, DOC outside the artifact's observed range. Extrapolation requires an explicit `--allow-extrapolation` flag (`predict_endpoint_range.py:17-29`). The experiment report distinguishes LOO from chronological evaluation, notes the latter has only three held-out events, and warns that neither estimates future performance (`prawnhub_ml_experiment_report.md`, “Evaluation” and “Limitations”).
- Existing tests cover baseline reference outputs, lower/upper DOC rejection, ignored sensor history, semantics labels, multi-culture request unit/DOC rejection, path/hash/metadata rejection, and nonfinite prediction guard implementation (`DocGrowthBaselinePredictionServiceTest.java:13-29`; `test_inference_contract.py:64-114`; `test_endpoint_range_experiment.py:71-82`).

## Findings and severity

| Severity | Finding | Evidence and impact |
|---|---|---|
| High | Android displays an estimate for every active culture DOC from 0 to 45, even though the baseline is derived from six legacy sample-range midpoints, not a validated individual-weight model. | `DocGrowthBaselinePredictionService.java:4-18,27-39`; `GrowthActivity.java:30-32`. The card is clearly labeled experimental/reference-only, which reduces but does not eliminate the risk that a displayed gram value is read as an actual prawn measurement. The trained multi-culture inference contract is separate and is not what this Android service calls. |
| Medium | The Android range check uses the broad endpoint range 0–45, while the source observations occur only at DOC 0, 7, 14, 21, 30, and 45. In-between DOC values are interpolation; they are not directly observed. DOC 0 also clips a negative regression output to 0 g, below the observed minimum endpoint (0.0007 g). | `DocGrowthBaselinePredictionService.java:10-12,27-39`; `prawnhub_ml_training_dataset.csv`; `prawnhub_ml_experiment_report.md`, “Dataset and method”. The implementation does not distinguish observed DOCs from interpolation or disclose the below-range output in the UI. |
| Medium | The legacy CLI can deserialize an arbitrary caller-supplied Joblib file before validating its contents or trust. | `predict_endpoint_range.py:19-26`. This is acceptable only for trusted local experiment artifacts; Joblib/pickle loading from untrusted files can execute code. The newer inference contract has a stricter path/digest check, but its default digest allowlist is empty and no provisioning process is present (`inference_contract.py:9-10,44-50`; `prawnhub_ml_inference_audit.md`, items 1 and 6). |
| Medium | The Android `PredictionResult.available(...)` factories accept any float, including negative or non-finite values, without validation. | `GrowthPredictionService.java:62-85`. The current baseline calculation is finite for its bounded integer DOC, but the shared boundary would allow a future service to display invalid numbers unless each implementation validates them. |
| Low | The current UI says “Experimental” and separates measurement/reference semantics, but the numeric value is visually prominent (28sp) and lacks a per-value uncertainty estimate. | `activity_growth.xml:43-74`. No uncertainty is calculated by the inspected models or contract; adding a confidence interval would be unsupported by current evidence. |
| Low | The Android baseline ignores `targetDays`; this is a DOC estimate and not a prediction for the configured harvest day. | `DocGrowthBaselinePredictionService.java:20-39`; `GrowthActivity.java:32`. Existing text says DOC-only, but the adjacent growth/harvest progress UI could still invite readers to connect the value with harvest timing. |

## Missing tests

- Android baseline: null `PredictionInput`; output finiteness/non-negativity; exact boundary values (0 and 45) are covered indirectly by reference outputs, but not stated as a boundary-focused test. Negative and above-range cases already exist, so do not duplicate them.
- Shared Android result contract: reject or safely represent `NaN`, positive/negative infinity, and negative weights if those values are invalid for all implementations. No test currently exercises the `PredictionResult.available` factories with invalid values.
- UI integration: a focused test that an inactive, harvested, or DOC-out-of-range culture never shows a stale numeric estimate; current service tests do not exercise `GrowthActivity` rendering. Avoid duplicating existing service-level unavailable cases.
- Python inference: explicit tests for negative DOC, boolean/fractional DOC, missing/extra request keys, model ID/version mismatch, unknown/malformed workflow manifests, wrong/missing target models, and empty/multiple/nonnumeric/NaN/infinite model outputs. The code implements several checks, but existing tests do not directly prove them (`test_inference_contract.py:80-114`).
- Legacy CLI: no test confirms that an arbitrary/untrusted artifact is refused before deserialization. This should be addressed only if the CLI is intended to accept non-repository artifacts; otherwise document its trusted-local-artifact-only boundary.
- No tests should assert invented confidence intervals or model accuracy. Current data cannot support either.

## Recommended next implementation steps

1. Keep the Android card’s experimental/reference-only wording and avoid presenting its value as a measured weight or harvest-day forecast.
2. Decide whether the UI should mark between-observation DOC values as interpolation and explicitly flag DOC 0's clipped 0 g output; make any display change only with product approval.
3. Add focused tests for shared Android result validity and the untested branches in the Python inference contract, avoiding cases already covered.
4. Keep the multi-culture inference path disabled until an eligible real dataset exists and an independently protected artifact trust anchor is provisioned. Do not use the legacy CLI with untrusted Joblib files.
5. Do not add uncertainty estimates until a suitable real multi-culture evaluation design can support them; report unsupported uncertainty as unavailable.

## Limitations

This is a source-and-test inspection, not a runtime test, artifact-signing review, or biological validation. The Android baseline's six legacy observations are one chronology and do not establish independent generalization. The multi-culture inference contract has no active trusted digest by default, and its metadata is not evidence of validation. UI review was based on source/layout text, not a rendered-device inspection. No confidence interval, calibrated uncertainty, or operational accuracy claim is supported by the inspected evidence.
