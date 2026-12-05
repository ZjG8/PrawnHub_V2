# Codex Task: Fix PrawnHub Growth Page Performance and Implement History-Based Harvest Prediction

## Project Context
I am working on my existing PrawnHub Android application in Android Studio using Java and XML.
- Project: `PrawnHub_V2`
- Package: `com.example.prawnhub_v2`
- Firebase Realtime Database history path: `/ShrimpHub/history`
- Grouped records: `timestamp`, `temperature`, `tds`, `turbidity`, `waterLevel`
- Legacy records may contain `timestamp`, `param_type`, `rec_val`, `status`
- ESP32 timestamps use Unix seconds (`now.unixtime()`); convert to milliseconds for Java date APIs.
- History has tens of thousands of records and the History screen has experienced freezes/ANR. The Growth page also lags or becomes unresponsive.
- Preserve the existing Java/XML architecture, Firebase schema, and ESP32 integration. Do not migrate to Flutter.

## Goals
1. Diagnose and fix Growth page lag.
2. Use real Firebase history to display latest sensor conditions and a bounded trend.
3. Estimate growth stage and target harvest date from the saved culture start date.
4. Implement a truthful baseline prediction now, clearly labeled as an estimate until a validated ML model exists.
5. Do not fabricate readings, model accuracy, confidence percentages, or harvest readiness.

## 1. Inspect Before Changing Code
Inspect the existing Growth Activity/Fragment, XML, models, chart code, Firebase listeners, culture-state storage, and any existing thresholds/model artifact. Briefly state the actual cause(s) of lag before implementing changes. Check for full-history reads, full snapshot logging, per-record logging, repeated listeners, UI-thread parsing/sorting, and rendering too many chart points. Do not guess the cause without inspection.

## 2. Fix Performance
- Never stringify/log the entire history snapshot or log every record/chart point.
- Do not scan/sort all tens of thousands of history entries each time Growth opens.
- Use bounded Firebase queries ordered by timestamp, limited to what Growth needs: recent valid values for current conditions and a documented time window for trend calculations.
- Prefer a small query for latest values and a separate bounded query for trends if appropriate.
- Parse and aggregate off the Android main thread; only update views on the main thread.
- Downsample trend points into hourly/daily buckets rather than charting every raw record.
- Parse `Long`, `Integer`, `Double`, and other numeric Firebase representations safely.
- Handle Unix-second timestamps and millisecond timestamps.
- Avoid per-record Firebase reads.
- Avoid duplicate listeners; remove listeners in the appropriate lifecycle methods.
- Provide loading, empty, and error states. Missing data must show `Unavailable`, not fake zeroes.
- Preserve `/ShrimpHub/history`; never delete or rewrite history to improve performance.

## 3. Growth Screen Layout
Implement or preserve this order:

### Culture-duration progress
- Circular progress indicator and `Growth Progress: N%`.
- Label it as culture-duration progress, not measured biological growth.
- Show culture start date, target harvest date, elapsed days, and remaining days.
- Clamp progress to 0–100% and handle missing dates or invalid intervals safely.

### Initial target date
- For a culture without an existing configured target duration, use **culture start date + 30 calendar days** as the initial planning estimate.
- Reuse an existing admin-configured culture duration if one exists and is intended for harvest planning.
- Do not silently reset the saved culture start date when opening the page.
- Persist culture dates consistently using the existing storage/database convention.
- Use `Asia/Manila` consistently and avoid off-by-one-day errors.
- Label it `Estimated target harvest date` and `30-day planning estimate` (or the configured duration). Make clear this is not confirmation of harvest readiness.

### Latest sensor conditions
Show latest valid values from `/ShrimpHub/history`:
- Temperature (°C)
- TDS/salinity using the existing verified unit and label; do not invent a conversion
- Turbidity using the existing calibrated unit
- Water level using the unit actually produced by the ESP32
Use the newest valid timestamp. Handle grouped and legacy records where possible. If a value is missing or invalid, show `Unavailable`. Do not confuse historical records with current root-level sensor values.

### Growth stage
Calculate a transparent **duration-based estimated stage** relative to the configured culture duration. Suggested configurable thresholds:
- Early stage: 0–24% of planned duration
- Developing stage: 25–49%
- Mid-growth stage: 50–74%
- Late growth / pre-harvest planning: 75–99%
- Target date reached: 100% or more

Use existing project terminology if available. Otherwise clearly state that these are duration-based estimates, not verified biological stages. Do not claim water-quality sensors alone measure prawn size, weight, molt stage, or readiness.

### Growth analysis and condition trend
- Reuse the app's existing configured sensor thresholds as the single source of truth.
- Calculate a transparent water-condition score from valid recent readings only when suitable thresholds already exist.
- Do not invent thresholds or arbitrary weights. Exclude sensors without validated thresholds and explain the limitation.
- Label the score as sensor-condition compliance, not measured prawn growth or survival.
- Use bounded, downsampled trend points. If there is insufficient data, show `Not enough history data yet`.
- Clearly distinguish observed values from estimates.

## 4. Harvest-Date Prediction: Baseline Now, ML Later
There is no validated ML model supplied unless one is found in the project. Implement a transparent baseline estimator instead of pretending a trained model exists:
1. Calculate target date as saved culture start date + 30 calendar days, unless a valid existing configured culture duration is already intended for this purpose.
2. Calculate elapsed and remaining days from the saved dates.
3. Use recent sensor history to describe water-condition stability/trend, but **do not shift the harvest date using invented weights or unsupported biological assumptions**.
4. Display the method, e.g.:
   - `Estimated target harvest date`
   - `Prediction method: baseline duration estimate`
   - `Confidence: not validated`
5. If the target date passes, display `Target date reached — confirm actual growth before harvesting`. Do not say the prawns are ready.
6. If no culture start date exists, show a prompt to set it. Do not silently assume today is the start date.
7. Add a small service seam such as `HarvestPredictionService` so a validated model can replace the baseline later.
8. If a model artifact exists, inspect its input features, format, training/evaluation notes, and integration before using it. Do not invent model accuracy or validation metrics.
9. Sensor readings (temperature, TDS, turbidity, water level) are environmental inputs; they do not directly establish prawn size/weight. A future validated model should be trained/evaluated against real outcomes such as measured size/weight, stocking date/density, species, feed records, and actual harvest dates if those labels are available.

## 5. Culture Controls
Keep or implement:
- `Set Start Date`: choose and persist a start date; recalculate progress and target date.
- `Harvest`: confirmation before marking culture harvested; preserve history and save a culture event/status instead of deleting history.
- `Reset Culture`: confirmation explaining what will reset. Reset only culture metadata/status, never `/ShrimpHub/history`.
- Prevent accidental state changes on page open.
- Reuse the existing culture state mechanism. If Firebase metadata is needed, use a dedicated path that does not interfere with history or ESP32 fields.

## 6. Suggested Data Flow
Separate the following where appropriate for the current architecture:
1. Firebase repository: bounded history and culture metadata reads.
2. Parser: grouped/legacy parsing and timestamp normalization.
3. Aggregator: recent summaries and bounded chart buckets.
4. Growth estimator: duration-based stage, progress, target date, remaining days.
5. UI: render state only; no expensive calculations in view-binding code.

Suggested names if useful: `GrowthRepository`, `HistoryRecordParser`, `GrowthMetrics`, `HarvestPredictionService`. Do not add unnecessary abstractions.

## 7. Data Integrity
- Never delete, overwrite, or bulk-rewrite `/ShrimpHub/history`.
- Do not fabricate history or hardcode sensor readings to fill the UI.
- Respect existing `dataStatus` labels such as `simulated_reconstruction`; do not silently present simulated records as real measurements.
- Do not modify ESP32 firmware/schema unless a verified compatibility issue requires it.
- Avoid unrelated changes to other screens.

## 8. Tests and Deliverables
1. Report actual cause(s) of lag before describing the fix.
2. List changed files and why.
3. Explain the baseline date calculation and limitations of sensor-only prediction.
4. Document the exact bounded Firebase query/window.
5. Run build and relevant tests; report actual results honestly.
6. Add unit tests for:
   - missing start date
   - start date + 30-day target
   - progress before/during/after target interval
   - target date already reached
   - seconds vs milliseconds timestamps
   - missing sensor values
   - grouped and legacy records
   - empty/invalid history
7. Do not claim emulator or live Firebase testing unless actually performed.
8. Provide manual test steps: set start date; verify target date; verify progress; add a real history record and verify latest values refresh; confirm trend stays responsive; test Harvest/Reset confirmations; repeatedly open/close Growth to check for duplicate listeners/ANRs.

## Important Principle
Implement a truthful baseline prediction now, with a clear path to a validated ML model later. Keep Growth responsive with a large history database, and never present an unvalidated estimate as scientifically confirmed harvest readiness.
