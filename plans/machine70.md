# Machine70 — Continuous Growth Research Integration

**Project:** PrawnHub V2  
**Project path:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`  
**Primary scope:** Android Growth screen + the existing continuous-growth research pipeline

## Objective

Integrate the existing Logistic/Gompertz continuous-growth research results into the Android Growth screen so the user can see what has actually been fitted, how the candidate models compare, and exactly why predictions are currently withheld.

This phase is a **research-diagnostics integration**, not permission to bypass the existing prediction-readiness safeguards. The current dataset contains six measured sample-range events from one chronology (DOC 0, 7, 14, 21, 30, and 45). The experiment can fit candidate curves diagnostically, but it is not prediction-ready and does not support DOC 49 extrapolation or harvest-time prediction.

Do not fabricate a DOC 49 estimate, harvest date, remaining days, confidence interval, or biological growth stage.

## 1. Audit the Existing Research Pipeline

Inspect these exact project files before changing anything:

- `tools/ml/continuous_growth_experiment.py`
- `tools/ml/artifacts/continuous_growth_v2_manifest.json`
- `tools/data/prawnhub_continuous_growth_experiment.md`
- `tools/data/prawnhub_ml_training_dataset.csv`
- `app/src/main/java/com/example/prawnhub_v2/GrowthActivity.java`
- `app/src/main/java/com/example/prawnhub_v2/GrowthPredictionService.java`
- `app/src/main/java/com/example/prawnhub_v2/ExperimentalRangeGrowthPredictionService.java`
- `app/src/main/java/com/example/prawnhub_v2/GrowthPredictionPresentation.java`
- `app/src/main/res/layout/activity_growth.xml`

Confirm the current manifest values and dataset fingerprint from the checked-out files. Do not copy stale values from this plan if the source files have legitimately changed.

## 2. Keep Prediction and Diagnostic States Separate

The Android screen must distinguish these states:

1. **Measured observations:** the six supplied minimum/maximum sample-range measurements.
2. **Candidate curve fit:** Logistic/Gompertz fit diagnostics computed from those observations.
3. **Supported prediction:** unavailable unless the research pipeline's readiness and validation gates pass.
4. **Extrapolation:** unavailable while the observed DOC range ends at 45 and the research pipeline does not authorize extrapolation.
5. **Harvest timing:** unavailable because no supported harvest-time model or actual harvest outcome labels exist.

Never display candidate curve parameters or fitted training values as if they were future measured/predicted prawn weights.

## 3. Add a Versioned Research Diagnostics Contract

Create a small, explicit Android-facing diagnostics contract sourced from the continuous-growth experiment manifest/report.

Requirements:

- Identify model `prawnhub-continuous-sample-range-growth`, version `2.0.0-research` (or the current source version).
- Display dataset observation count, culture/chronology count, and observed DOC range.
- Display Logistic and Gompertz candidate fit diagnostics only when the source manifest contains finite, valid values.
- Candidate metrics may include training RMSE and fitted asymptote parameters for minimum/maximum endpoints.
- Label training RMSE as in-sample fit error, not validation error or prediction uncertainty.
- Do not label covariance stability as calibrated confidence.
- Display readiness status and the exact blocking reasons supplied by the experiment.
- Verify the manifest/diagnostics asset using a pinned SHA-256 or an equivalently fail-closed integrity mechanism. Do not trust arbitrary mutable JSON or bypass model identity checks.
- If verification, parsing, schema validation, or required fields fail, show a clear diagnostics-unavailable state.

Do not provision a predictor artifact in this phase. The current manifest explicitly says `research_pipeline_no_approved_predictor`.

## 4. Integrate the Growth Screen

Add a compact section to the existing Experimental Sample-Range Prediction card or a nearby research-details card.

The UI should show:

- Research model name and version.
- Candidate comparison: Logistic vs Gompertz.
- Number of measured range events and culture/chronology count.
- Observed DOC range.
- Prediction readiness: **Not ready**.
- Why readiness fails (current expected blockers: fewer than five independent cultures, fewer than fifteen genuine sample-range events, and DOC 49 is beyond observed DOC 0–45).
- A clear distinction between in-sample fit diagnostics and future predictions.

Keep the existing verified Random Forest v1 card behavior unchanged. For current DOC 49, it must continue to say that its verified DOC 0–45 model cannot provide a supported estimate.

Do not replace the existing sample-range endpoint model with the research diagnostic values.

## 5. Harvest Prediction & Progress

Keep ML harvest prediction, estimated harvest date, days remaining, and progress unavailable.

Explain that:

- The Logistic/Gompertz experiment does not currently provide an approved future growth prediction.
- The existing Random Forest predicts DOC-based sample-range endpoints only.
- The project has no actual partial/final harvest outcome labels.
- The provisional 15 g, 20–25 g, and 25–30 g weight references are classification references, not training labels or proof of harvest readiness.

Do not add a manually configured target duration or harvest date.

## 6. Growth Stage

Keep elapsed-DOC stage classification clearly labeled as provisional and time-based. Do not derive biological maturity or harvest readiness from candidate curve parameters or environmental sensor history.

Do not use water temperature, salinity/TDS, turbidity, or water level as weight labels.

## 7. Protected Features

Do not modify:

- ESP32/Arduino firmware.
- Pump controls or Firebase control paths.
- Firebase History records or History behavior.
- Authentication or role handling.
- Firebase rules or Firebase configuration.
- Feeder, aerator, filter, or motor controls.
- Admin dashboard.
- Reports/exports.
- Unrelated Android modules.

Keep existing model v1 artifacts, manifest, hashes, verifier, and inference safeguards unchanged.

## 8. Tests

Add tests for:

- Valid diagnostics manifest parsing.
- Wrong model ID/version.
- Dataset fingerprint or manifest hash mismatch.
- Missing/malformed candidate metrics.
- NaN/infinite/negative diagnostic values.
- Explicit not-ready status.
- One chronology/six observations remains not prediction-ready.
- DOC 49 remains unavailable for supported prediction.
- Harvest date and remaining days remain unavailable.
- UI formatting never calls training RMSE a prediction interval.

Run:

```powershell
python -m unittest discover -s tools/ml -p "test_*.py"
.\gradlew.bat testDebugUnitTest
.\gradlew.bat assembleDebug
git diff --check
```

If Gradle cannot run because of environment/network/cache issues, report the exact failure rather than claiming success.

## 9. Final Report

Report:

1. Files changed.
2. Exact diagnostics values sourced from the current manifest/report.
3. Integrity mechanism and pinned hash.
4. Android UI behavior at DOC 49.
5. Why growth prediction and harvest timing remain unavailable.
6. Python and Android test results.
7. Confirmation that protected features and Random Forest v1 artifacts were untouched.

**Critical acceptance rule:** Machine70 succeeds when the existing Logistic/Gompertz research work is accurately and securely visible in the Growth screen without being misrepresented as a supported prediction. Do not remove readiness gates, fabricate data, or force extrapolation just to display a number.
