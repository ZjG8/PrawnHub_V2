# PrawnHub V2 — ML-Only Development Continuation

**Project:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Objective

Continue developing the existing PrawnHub machine-learning functionality.

Work exclusively on machine learning. Preserve every existing non-ML application feature and its behavior.

## Scope

Inspect only the relevant ML implementation and supporting files, including:

- `tools/ml/`
- `tools/data/` ML datasets and reports
- Existing Random Forest model artifacts
- Model manifests and inference contracts
- ML-related tests
- Existing Growth prediction service files, only where necessary to understand ML integration

## Existing ML decisions — MUST PRESERVE

1. Existing endpoint-range Random Forest architecture.
2. Separate `min_weight_g` and `max_weight_g` prediction targets.
3. Existing six-observation dataset from one culture.
4. Experimental sample-range predictions only.
5. Existing model identity, versioning, hashes, and inference safeguards.
6. Fail-closed behavior when model verification or inference validation fails.

Do not fabricate observations, duplicate records to inflate dataset size, or claim scientific validation.

## Strict change restrictions

Do not modify:

- Pump controls or ESP32 communication
- Firebase configuration, database rules, or Cloud Functions
- Authentication or authorization
- History functionality
- Feeder functionality
- Reports or exports
- Dashboard layout or navigation
- Unrelated Android screens or modules

Do not redesign existing features.

## First task: inspect and report

1. Identify which ML development phases are complete.
2. Identify unfinished or incomplete ML functionality.
3. Inspect the current training and inference pipeline.
4. Verify model artifacts, manifests, hashes, and model versions.
5. Review existing tests and identify missing ML-specific tests.
6. Identify what prevents the model from producing a verified experimental prediction.
7. Determine whether additional real, independently collected labeled observations are needed before meaningful model improvement.

## Implementation rules

- Do not retrain or replace the existing model without a justified ML-specific reason.
- Do not modify unrelated application files.
- Preserve existing experimental warnings.
- Do not weaken validation or security checks to force predictions to appear.
- If implementation requires changes outside the allowed ML scope, stop and explain why.

## Final report

Provide:

- Completed ML components
- Remaining ML components
- Current model and inference architecture
- Dataset limitations
- Test results
- Model verification results
- Recommended next ML-only development phase

Do not make unrelated changes.