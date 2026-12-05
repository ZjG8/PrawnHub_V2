# PrawnHub — Demonstrate Existing Growth Machine Learning Model

Project:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## OBJECTIVE

I need to demonstrate to our capstone panelists that our existing Random Forest prawn growth prediction model actually works and explain how it generates predictions.

The project audit already identified these files:

- `app/src/main/assets/ml/endpoint_range_rf_v1.tsv`
- `app/src/main/assets/ml/endpoint_range_rf_v1.manifest.properties`
- Existing experimental growth prediction service and model classes.
- `tools/data/prawnhub_ml_training_dataset.csv`

The existing model predicts lower and upper endpoints of a representative sample-weight range using DOC as its input.

## TASK 1 — Verify model loading

Identify the exact class and method that loads the packaged model.

Verify:
- The model asset exists.
- The model can be parsed and loaded.
- Both lower and upper prediction models are available.
- The manifest and model files are consistent.

## TASK 2 — Execute actual predictions

Use the existing model inference implementation.

Run predictions for these inputs, if within its supported range:

DOC 0, 7, 14, 21, 30, 37, and 45.

For every input, display:
- DOC input.
- Predicted lower weight endpoint in grams.
- Predicted upper weight endpoint in grams.
- Whether inference succeeded.
- Any errors encountered.

Do not invent or estimate prediction outputs.

## TASK 3 — Verify prediction behavior

Test:
- Repeated input produces consistent results.
- Predictions contain valid, positive, ordered lower and upper endpoints.
- Unsupported DOC46 and DOC63 are rejected or handled according to the existing implementation.
- Invalid inputs are handled safely.

## TASK 4 — Explain the algorithm

Trace the actual implementation and explain:
- What Random Forest Regression does.
- Why there are two regression outputs.
- How the DOC input reaches the trained model.
- How the model produces the predicted weight endpoints.
- Whether target values use logarithmic transformation and exponential inverse transformation.

Use the actual source code, not assumptions.

## TASK 5 — Demonstration evidence

Provide:
1. Exact class and method names.
2. Actual prediction output table.
3. Relevant source-code references.
4. Model loading success or failure.
5. Test execution results.
6. A simple explanation suitable for capstone panelists.

## STRICT RESTRICTIONS

- Do not modify Android application files.
- Do not change GrowthActivity or any UI.
- Do not retrain, replace, or overwrite the model.
- Do not modify Firebase, database rules, ESP32 firmware, or dependencies.
- Do not fabricate prediction results.
- Do not claim the model is scientifically validated based only on successful inference.
- If the existing inference method cannot be executed without modifying project files, explain the limitation and propose a temporary, non-invasive way to demonstrate it.

The goal is to prove the existing model performs actual inference, not to redesign the application.