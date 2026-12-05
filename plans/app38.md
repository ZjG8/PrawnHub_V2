# PrawnHub — Standalone Machine Learning Demonstration

Create a standalone machine learning demonstration for the existing PrawnHub prawn growth prediction model.

## Main objective

Demonstrate that our existing Random Forest growth prediction model can successfully load, accept DOC input, execute inference, and produce predicted sample-weight range endpoints.

## Strict restrictions

1. Do NOT modify the Android application.
2. Do NOT modify any existing Java application source files.
3. Do NOT modify Firebase configuration, database records, or security rules.
4. Do NOT modify ESP32 firmware.
5. Do NOT retrain, replace, or regenerate the existing ML model.
6. Do NOT change existing model assets.
7. Do NOT create fake predictions or hardcode prediction outputs.
8. Preserve all existing user changes.

## Existing model files

Inspect these files:

- `app/src/main/assets/ml/endpoint_range_rf_v1.tsv`
- `app/src/main/assets/ml/endpoint_range_rf_v1.manifest.properties`

Inspect the existing inference implementation:

- `VerifiedEndpointRangeModel.java`
- `ExperimentalRangeGrowthPredictionService.java`
- `VerifiedEndpointRangeModelTest.java`

Find their exact locations in the project before proceeding.

## Implementation requirements

Create a separate demonstration project outside the Android application, preferably:

`Desktop/PrawnHub_ML_Demonstration`

Reuse the existing verified model inference implementation. Prefer compiling and executing the existing plain-Java model code rather than rewriting its prediction algorithm.

If Android-specific dependencies prevent direct reuse, explain the issue and implement the smallest isolated JVM-compatible runner using the exact existing inference logic. Verify that the results match the existing implementation.

The standalone program must:

1. Load and validate the actual model manifest and TSV.
2. Display model-loading status.
3. Accept DOC input from the user.
4. Execute actual Random Forest inference.
5. Display predicted minimum and maximum sample-range endpoints in grams.
6. Reject unsupported DOC values outside 0–45.
7. Allow multiple predictions without restarting.
8. Demonstrate deterministic output by repeating an input.
9. Display the model's experimental and validation limitations.

## Example verification

The existing verified implementation previously produced:

| DOC | Predicted minimum (g) | Predicted maximum (g) |
|---:|---:|---:|
| 0 | 0.002576044 | 0.004035119 |
| 7 | 0.007267166 | 0.011601976 |
| 14 | 0.056677511 | 0.133164343 |
| 21 | 0.340190984 | 0.562337875 |
| 30 | 0.757342426 | 0.972018399 |
| 37 | 0.842267842 | 1.070371854 |
| 45 | 1.009495332 | 1.282888099 |

Use these as verification references, not hardcoded outputs.

## Additional deliverables

Create:

- `README.md` explaining how to run the demonstration.
- `run_demo.bat` for convenient Windows execution.
- A results file containing actual outputs from executed predictions.
- A short explanation of how the Random Forest model works.
- A list of limitations and validation results.

Keep the interface simple and suitable for a capstone panel presentation.

## Final verification

Before reporting completion:

1. Run the standalone program.
2. Test DOC0, DOC7, DOC14, DOC30, DOC37, and DOC45.
3. Test DOC46 and confirm rejection.
4. Repeat DOC30 and verify identical output.
5. Compare outputs against the existing verified implementation.
6. Confirm that no Android app, Firebase, ESP32, or existing model files were modified.

Report exactly which files were created and which tests passed. Do not claim success for tests that were not executed.