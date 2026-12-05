# Machine71 — Verified Growth Measurement Collection and Dataset Expansion

**Project:** PrawnHub V2  
**Project path:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`  
**Scope:** ML data provenance, measurement capture, dataset validation, and research-pipeline refresh

## Objective

Prepare PrawnHub to collect and maintain real prawn-weight observations from the ongoing culture and future independent culture cycles. Expand the continuous-growth research dataset only with verified measurements supplied by the farm.

Machine71 is a **data-quality and collection phase**, not permission to fabricate observations, infer prawn weights from Firebase sensor telemetry, or bypass the current model-readiness gates.

The current source dataset is:

`tools/data/prawnhub_ml_training_dataset.csv`

It contains six verified sample-range events at DOC 0, 7, 14, 21, 30, and 45. Each event records the observed low/high weight range among five representative prawns. The values are not means or individual weight records. The current experiment identifies one chronology, six events, and no actual harvest outcome labels.

## 1. Audit and Preserve Existing Data

Before editing:

- Read the current dataset, its provenance notes, the continuous-growth experiment, manifest, tests, and Machine70 implementation (if already completed).
- Record the current SHA-256 and row count.
- Preserve all six original observations exactly, including units, dates, DOC, sample size, and semantics.
- Do not rewrite old ranges as means or invent five individual measurements from a range.
- Do not assign an independently verified culture ID to the existing chronology unless the farm confirms it. Preserve the existing legacy provenance.
- Do not edit or delete Firebase History records.

## 2. Define a Versioned Measurement Event Schema

Create a documented, versioned schema for future verified weight-sampling events. Each event must support:

Required fields:
- `sampling_event_id`: unique stable identifier; never reuse.
- `culture_id`: farm-confirmed stable identifier for the culture cycle. If unknown, reject the event from model training rather than inventing an ID.
- `sampling_date_ph`: actual local sampling date in ISO `YYYY-MM-DD`.
- `culture_day`: integer DOC calculated from the confirmed culture start date and sampling date; validate it against any farm-recorded DOC.
- `sample_size_prawns`: actual number of prawns weighed.
- `min_weight_g`: observed minimum individual weight, converted to grams.
- `max_weight_g`: observed maximum individual weight, converted to grams.
- `weight_target_semantics`: explicitly identify whether values are individual sample range endpoints, measured mean, or another documented statistic.
- `weight_target_provenance`: identify the original farm record/source and who supplied or verified it.

Optional fields:
- `individual_weights_g`: actual individual weights only when each sampled prawn was weighed and recorded.
- `mean_weight_g`: only when calculated from actual individual measurements or a documented measured mean.
- `sampling_method`, `scale_resolution_g`, `scale_id`, `operator_note`, `recorded_at_ph`, and source attachment/reference.

Validation:
- Reject non-finite, negative, zero, or physically impossible values.
- Require `min_weight_g <= max_weight_g`.
- Require sample size to be a positive integer.
- Require dates and DOC to agree with the confirmed culture start date; report mismatches instead of silently changing them.
- Validate unit conversions explicitly (mg to g); retain original reported text for audit.
- Prevent duplicate `sampling_event_id` and duplicate event records.
- Never silently overwrite a previously accepted observation. Corrections must be traceable with old value, corrected value, reason, and provenance.

## 3. Add an Append-Only Farm Measurement Intake Workflow

Implement the smallest safe workflow appropriate to the existing project architecture. Prefer a local CSV/JSON intake template and a validator if adding an Android form would require unrelated architectural changes.

The workflow must:
- Make it easy to append a new real sampling event from the ongoing culture.
- Clearly tell the operator to weigh each sampled prawn individually if individual values are to be recorded.
- If only minimum and maximum are available, accept those as range endpoints and preserve that exact meaning.
- Capture the actual sample count; do not assume five for future events.
- Require confirmation of culture identity and start date before assigning culture ID/DOC.
- Keep environmental telemetry separate from biological weight labels.
- Never use temperature, salinity/TDS, turbidity, water level, feed, or pump states as substitute weight measurements.

Do not invent a new sample or auto-populate an example as a training row. Example templates must be clearly marked as examples and excluded from training.

## 4. Harvest Outcome Schema (No Fabricated Outcomes)

Define a separate optional harvest-event schema for future actual outcomes:

- `harvest_event_id`
- `culture_id`
- `harvest_date_ph`
- `culture_day`
- `harvest_type` (`partial` or `final`)
- `harvest_fraction` or actual harvested count/biomass, if recorded
- actual measured individual-weight distribution or documented low/high/mean
- sample size and measurement provenance
- source/verification note

Do not create harvest rows for the current culture unless the farm supplies an actual harvest event. Since the current culture is ongoing, harvest outcomes remain absent.

Do not treat provisional 15 g, 20–25 g, or 25–30 g references as actual harvest labels.

## 5. Dataset and Research Pipeline Integration

- Keep the current six-event dataset intact.
- Add only user/farm-confirmed future measurements.
- Keep a raw append-only measurement ledger separate from any normalized/model-ready dataset.
- Generate the model-ready CSV deterministically from validated ledger records.
- Include culture IDs and event IDs in the normalized dataset.
- Update the dataset fingerprint and manifest only when real records are added.
- Re-run Logistic/Gompertz diagnostics after additions.
- Continue to require culture-disjoint evaluation. Events from one culture must never be split across train and validation folds.
- Keep the current five-independent-culture, three-events-per-culture, and fifteen-event checks as engineering safeguards; document that these are not scientifically proven sufficiency thresholds.
- Do not mark the model prediction-ready merely because a row-count threshold is reached.
- Continue to withhold extrapolation unless the model has evidence and validation across the relevant DOC range.
- Do not generate a harvest date unless actual harvest outcomes and an independently evaluated harvest-timing method support it.

## 6. Ongoing Culture Measurement Guidance

The ongoing culture is the existing chronology whose last recorded sample is DOC 45 on November 15, 2026.

When the farm next performs a real sampling:
- Record the actual sampling date.
- Derive DOC from the confirmed October 1, 2026 culture start date and verify it against farm records.
- Record the number of prawns actually sampled.
- Record the actual minimum and maximum individual weights, or all individual weights if available.
- Record scale precision and units.
- Do not backfill DOC 49 or any other date unless a real measurement was taken on that date.
- Do not assume the culture has reached a particular weight based on the curve fit.

## 7. Protected Features

Do not modify:
- ESP32/Arduino firmware.
- Pump controls or Firebase control paths.
- Firebase History records or History UI.
- Authentication, role handling, or Firebase rules/configuration.
- Feeder, aerator, filter, or motor controls.
- Admin dashboard.
- Reports/exports.
- Existing Random Forest v1 artifacts, hashes, verifier, or inference safeguards.
- Machine70 research diagnostics integration, except for a clearly necessary, isolated data-contract compatibility change.

## 8. Tests

Add automated tests for:
- Valid range-only event with correct semantics.
- Valid event containing actual individual weights.
- Actual mean calculation only from supplied individual measurements.
- mg-to-g conversion and preservation of original reported units/text.
- Min/max order validation.
- Missing or unknown culture ID.
- Date/DOC mismatch.
- Invalid sample size.
- Negative, zero, NaN, and infinite weights.
- Duplicate event IDs and duplicate events.
- Corrections remain auditable and do not silently overwrite history.
- Example/template rows are excluded from training.
- Old six observations remain unchanged.
- Model-ready export is deterministic.
- Culture-disjoint evaluation remains intact.
- No environmental sensor field is used as a weight target.
- No harvest outcome is fabricated for the ongoing culture.

Run:

```powershell
python -m unittest discover -s tools/ml -p "test_*.py"
.\gradlew.bat testDebugUnitTest
.\gradlew.bat assembleDebug
git diff --check
```

If no Android code changes are made, explain why Gradle tests were still run or report the appropriate scope. If a command fails, report the exact failure.

## 9. Final Report

Report:
1. Files added/changed.
2. Measurement event schema and version.
3. Existing six observations and their unchanged fingerprint, unless actual new data was supplied.
4. How a new real measurement is entered, validated, and appended.
5. How future culture IDs are confirmed.
6. How harvest outcomes will be recorded when actual harvest occurs.
7. Test results.
8. Confirmation that protected features and existing model artifacts were untouched.

**Critical acceptance rule:** Machine71 prepares a trustworthy, auditable path for adding real measurements. It must not create synthetic farm observations or claim that the model is prediction-ready.
