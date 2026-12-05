# PrawnHub V2 — ML-Driven Harvest Prediction and Growth Progress

**Project:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Objective

Change the Growth page's harvest progress design so that harvest timing is intended to be predicted by machine learning rather than manually configured through Settings.

The desired Growth page should display:

- ML-estimated harvest date.
- Estimated days remaining.
- Growth progress toward predicted harvest.
- Current growth stage.
- Existing experimental sample-range weight prediction.

## 1. Audit Existing ML Capabilities

Inspect the current ML pipeline, dataset, model artifacts, prediction services, Firebase data, and GrowthActivity.

Determine:

- What the existing model actually predicts.
- Whether any existing dataset contains actual harvest dates or harvest outcomes.
- Whether measured prawn weights are available and independently labeled.
- Whether the existing data can support a harvest-time prediction.
- Whether a separate model or prediction target is necessary.

Do not assume the existing endpoint-range model predicts harvest dates.

## 2. Harvest Prediction Requirements

The intended prediction must estimate when the prawns are expected to reach a clearly defined harvest-weight criterion.

Inspect the existing literature references and project documentation for the intended harvest-weight criteria. Keep reference classifications separate from model predictions.

A harvest prediction model requires appropriate historical observations, including actual measured weights and harvest outcomes across independent cultures.

Do not manufacture training labels or derive fake harvest dates from the existing six observations.

If the available data are insufficient, do not create a fake ML model or arbitrary prediction. Report the missing data and implement an honest unavailable state.

## 3. Growth Progress

Once a legitimate harvest prediction model is available:

- Display the predicted harvest date.
- Calculate days remaining using the current Philippine date.
- Calculate progress against the model-estimated culture duration.
- Update the estimate when new eligible observations arrive.
- Clearly distinguish model estimates from actual harvest records.
- Handle unavailable predictions and expired estimates safely.

Do not require a manually configured harvest duration in Settings for this ML-driven feature.

## 4. Growth Stage

Inspect the existing stage classification.

Keep DOC-based categories clearly labeled as elapsed-time categories unless a separately supported biological growth-stage model is available.

Do not claim that DOC alone establishes biological maturity.

## 5. Preserve Existing Model

Keep the existing model:

- `prawnhub-growth-sample-range-rf`
- Version `v1`
- Separate minimum and maximum endpoint models.
- DOC input range 0–45.
- Existing manifest, hashes, validation, and fail-closed behavior.

Do not expand its supported range or repurpose its output as a harvest-date prediction.

## 6. Protected Features

Do not modify ESP32, pump controls, Firebase rules, authentication, History records, feeder, reports, or unrelated application features.

Keep all existing functioning features intact.

## 7. Testing and Report

Run Python ML tests, Android unit tests, and:

`.\gradlew.bat assembleDebug`

Report the actual feasibility of harvest-date prediction, required training data, implementation changes, and test results.

**Important:** Implement only what the available evidence and data support. If a real harvest prediction cannot yet be produced, explain precisely what data collection is needed rather than displaying an invented date or percentage.