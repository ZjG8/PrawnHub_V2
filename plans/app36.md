# PRAWNHUB V2 — MACHINE LEARNING VERIFICATION AUDIT

## OBJECTIVE

Perform a comprehensive, READ-ONLY audit of the actual machine learning implementation in PrawnHub V2.

Verify:

1. Training dataset and data provenance.
2. Actual algorithms, input variables, and prediction outputs.
3. Model artifacts and Android application integration.
4. Evaluation methodology and predictive performance.

The purpose is to establish what machine learning PrawnHub genuinely implements and what claims can be defended during the capstone presentation.

## STRICT SAFETY REQUIREMENTS

- Do not modify, create, delete, or overwrite project files.
- Do not modify Firebase data or security rules.
- Do not modify ESP32 firmware.
- Do not retrain or replace any model.
- Do not change Android UI or application logic.
- Do not install dependencies or change Gradle configuration.
- Preserve all existing Git changes.
- You may inspect source files, datasets, model metadata, training scripts, tests, and documentation.
- If a calculation requires a temporary script or output file, do not create it inside the project. Report that limitation instead.

## PART 1 — TRAINING DATASET AND PROVENANCE

For every ML model:

1. Locate its original training dataset.
2. Identify the exact filename and directory.
3. Identify its source:
   - Physical farm sensor readings
   - Manually recorded farm measurements
   - Public dataset
   - Simulated or reconstructed dataset
   - Other source
4. Identify the number of observations and date range.
5. List all input features and target variables.
6. Determine whether data contains missing values, duplicates, outliers, or synthetic records.
7. Determine whether the training dataset is separate from the testing dataset.
8. Identify any preprocessing, normalization, feature engineering, or data filtering.

Do not assume a dataset is real merely because its filename or documentation says so.

## PART 2 — ALGORITHM AND MODEL IMPLEMENTATION

Inspect the actual implementation of:

A. Environmental forecasting model
B. Prawn growth prediction model

For each model, report:

- Exact algorithm.
- Model architecture or configuration.
- Training implementation.
- Input features.
- Prediction target.
- Prediction horizon or supported DOC range.
- Model artifact filename and location.
- Model loading and inference implementation.
- Whether the Android application actually invokes the inference code.
- Which screen displays the prediction.

Verify that the documented algorithm matches the actual implementation.

## PART 3 — MODEL PERFORMANCE AND VALIDATION

Find all reported evaluation metrics and their calculation code.

Verify:

- MAE
- RMSE
- R²
- Training/test split
- Validation strategy
- Baseline comparison
- Number of evaluation observations
- Whether the evaluation is chronological where appropriate
- Whether any training observations also appear in the test set
- Whether preprocessing was fitted only on training data
- Whether future information leaks into earlier predictions

For time-dependent models, determine whether random splitting produces misleading results.

If the original dataset and required dependencies are available, independently reproduce the reported metrics without modifying the project.

If reproduction is impossible, state exactly what is missing. Never invent metrics.

## PART 4 — MODEL-SPECIFIC INVESTIGATION

### Environmental forecasting

Check each forecast target separately:

- Temperature
- TDS
- Turbidity
- Water level

Report each target's MAE, RMSE, R², baseline performance, units, evaluation sample size, and validation method.

Determine whether each model performs better than a simple baseline.

Do not assume a model is reliable merely because it produces numerical predictions.

### Prawn growth prediction

Inspect the endpoint-range Random Forest model.

Verify:

- Whether the expected trained model artifact exists.
- Whether the manifest and checksum are valid.
- Whether the model supports DOC0–45 or another range.
- Whether GrowthActivity actually invokes the model.
- Whether the model predicts individual sample-range endpoints or pond-wide average weight.
- Whether the growth dataset represents independent cultures or only one culture chronology.
- Whether DOC63 is outside the supported prediction range.

Do not generate or claim a DOC63 ML prediction if the model does not support it.

## PART 5 — FINAL EVIDENCE REPORT

Provide these sections:

1. Environmental model findings.
2. Growth model findings.
3. Training dataset provenance.
4. Actual algorithms and input/output variables.
5. Model artifact verification.
6. Android integration status.
7. Independently verified evaluation metrics.
8. Data leakage and validation assessment.
9. Unsupported ML claims that should not be presented.
10. Recommended next steps.

For every finding, include:

- Exact filename.
- Exact source line numbers or dataset location.
- Relevant code or metadata evidence.
- What the evidence establishes.
- What remains unknown.

Use these verdicts:

- VERIFIED — supported by direct evidence.
- PARTIALLY VERIFIED — some evidence exists, but important details remain unconfirmed.
- NOT VERIFIED — evidence is missing.
- NOT IMPLEMENTED — the required implementation does not exist or is not connected.

Conclude with a separate assessment:

A. Can the environmental ML model be demonstrated?
B. Can the growth ML model be demonstrated?
C. Which metrics can legitimately be presented?
D. Which claims must be excluded from the capstone defense?

Do not change anything in the application. This is an investigation and verification task only.