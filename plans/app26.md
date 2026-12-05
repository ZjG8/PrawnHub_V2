# PRAWNHUB V2 — READ-ONLY ML AND HARVEST VERIFICATION AUDIT

Project:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

Package:
`com.example.prawnhub_v2`

## OBJECTIVE

Determine whether:

1. The machine-learning model is actually integrated and executing in the Android application.
2. Its predictions are supported by the available training and validation evidence.
3. The actual December 3, 2026 harvest was saved successfully.
4. The harvested culture is correctly displayed in Growth Activity and any previous-culture history.
5. The app is using consistent Firebase paths for harvest creation and historical culture retrieval.

This is an investigation, NOT an implementation task.

## STRICT RULE: DO NOT MODIFY ANYTHING

- Do not edit Java files.
- Do not edit XML files.
- Do not edit Python or ML files.
- Do not change model artifacts.
- Do not modify Firebase data or rules.
- Do not change ESP32 firmware.
- Do not run database writes, resets, migrations, or cleanup.
- Do not install or update dependencies.
- Do not overwrite uncommitted changes.

Inspect the current Git working tree first.

## PART 1 — MACHINE LEARNING IMPLEMENTATION

Inspect:

- `GrowthActivity.java`
- All Growth-related prediction services.
- `app/src/main/assets/ml/`
- `endpoint_range_rf_v1` model files and metadata.
- Model loader and inference classes.
- Feature preparation and preprocessing.
- ML training scripts.
- Model evaluation reports.
- Unit tests.

Answer these questions with file and line references:

1. Does the Random Forest model actually exist?
2. Is it packaged in the Android application?
3. Which class loads it?
4. Which method invokes inference?
5. Is that method actually called when Growth Activity opens or when a prediction is requested?
6. What exact input features does it require?
7. Does Android preprocessing match the training pipeline?
8. What exact outputs does it produce?
9. Does it predict low/high prawn sample-weight endpoints, individual weight, or harvest date?
10. What DOC range is supported?
11. What happens when DOC is outside the supported range?
12. Are model integrity checks and artifact fingerprints verified?
13. Are predictions displayed as actual measurements or clearly labeled estimates?

Do not assume the model works simply because an asset exists.

### ML validation

Inspect actual evaluation results.

Report:
- Dataset observation count.
- Independent culture/chronology count.
- Training method.
- Validation method.
- MAE.
- RMSE.
- Any held-out test results.
- Known limitations.

Determine whether reported metrics represent training performance, cross-validation, or independent testing.

Do not call training RMSE accuracy.

Determine whether the current DOC63 observation can be evaluated by the RF v1 model. The corrected measured range is 9–11 g, December 3, 2026.

Do not extend the model's supported DOC range or fabricate an inference result.

## PART 2 — HARVEST SAVE IMPLEMENTATION

Trace the actual harvest button/action from the UI to Firebase.

Identify:

- Which button records a harvest.
- Which confirmation dialog is used.
- Which Java method handles confirmation.
- Which Firebase paths are written.
- Which fields are written.
- Whether culture status becomes `harvested`.
- Whether `harvested_at` is saved.
- Whether completed-culture records are created.
- Whether the write waits for Firebase success before reporting success.
- What happens when the write fails.
- Whether the original culture measurements are preserved.

Pay special attention to these potentially different paths:

- `/growth`
- `/growth/cultures`
- `/growth/completed_cultures`
- `/growth/harvest_records`

Determine which paths actually exist in the current implementation. Do not assume these paths are interchangeable.

## PART 3 — HARVEST DISPLAY IMPLEMENTATION

Trace how the app retrieves completed cultures.

Inspect:

- GrowthActivity previous-culture history.
- Any previous-culture history activity or dialog.
- Any HistoryActivity harvest section, if still present.
- Any report-related harvest retrieval code.

Determine:

1. Which Firebase path is read?
2. Which status values are accepted?
3. How culture IDs are identified.
4. How harvested cultures are sorted.
5. How measurements are associated with a culture.
6. Whether records from `/growth/completed_cultures` are also recognized.
7. Whether a saved harvest can exist in Firebase but remain invisible because the UI reads a different path.

Identify any mismatch between the harvest write path and the historical display read path.

## PART 4 — DECEMBER 3, 2026 HARVEST VERIFICATION

The farm record supplied for this audit is:

- Culture start date: October 1, 2026.
- Harvest date: December 3, 2026.
- Culture day: DOC63.
- Corrected measured individual prawn sample range: 9–11 g.

Check whether the current code can represent this completed culture correctly.

If a Firebase connection is already configured and an authorized read-only session is available, inspect the relevant existing records without modifying anything.

Never expose Firebase credentials, access tokens, private keys, or user secrets.

If live Firebase access is unavailable, explicitly state that the database record cannot be verified from the source code alone.

Do not fabricate a culture ID, harvest record, harvest quantity, or biomass.

## PART 5 — TESTS AND BUILD EVIDENCE

Inspect existing tests and previous build evidence.

Run only safe, non-destructive local verification commands if the environment permits:

- `.\gradlew.bat testDebugUnitTest`
- `.\gradlew.bat assembleDebug`
- `git diff --check`

Do not claim that live Firebase or emulator testing was performed unless it actually was.

## PART 6 — REQUIRED FINAL AUDIT REPORT

Provide four separate verdicts:

### A. ML Runtime
Choose:
- Working and verified.
- Integrated but runtime execution unverified.
- Model loads but inference fails.
- Model missing or incompatible.
- Prediction withheld because input is outside supported range.

Explain the evidence.

### B. ML Reliability
Choose:
- Independently validated.
- Experimentally evaluated only.
- Insufficient data for validation.
- Evaluation unavailable.

Explain the dataset size, independent culture count, and metrics.

### C. Harvest Saving
Choose:
- Successfully saved and verified in Firebase.
- Implemented but live save unverified.
- Save operation failing.
- Harvest record missing.

Explain the actual write path and fields.

### D. Harvest Display
Choose:
- Correctly displayed.
- Saved but not displayed.
- Display implementation missing.
- Cannot verify without live Firebase data.

Explain the actual read path and any schema mismatch.

Finally provide:
- Exact files inspected.
- Exact Firebase paths found.
- Relevant methods and line numbers.
- Build/test results.
- Identified bugs.
- Recommended minimal corrections, without implementing them.

## FINAL RULE

This audit must establish what is actually working, what is only implemented, what is experimentally evaluated, and what remains unverified.

Do not modify the project. Do not invent successful predictions or harvest records.