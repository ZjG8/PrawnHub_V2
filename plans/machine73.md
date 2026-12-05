# Machine73 — Growth Dashboard Integration and Acceptance Testing

**Project:** PrawnHub V2  
**Project path:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`  
**Plan type:** Android Growth feature integration, research transparency, and acceptance testing

## 1. Objective

Complete the Growth feature as a clear, reliable interface for presenting:

- verified historical prawn sample-range measurements;
- the current culture day and observed measurement coverage;
- research-model diagnostics, only if Machine70 is implemented and its integrity checks pass;
- future measurement collection status, only if Machine71 is implemented;
- harvest-outcome evaluation status, only if Machine72 is implemented and actual outcomes exist.

The screen must distinguish measured data, fitted research curves, supported predictions, and unavailable outputs. It must not imply that a candidate curve is a validated predictor or that a weight threshold crossing is an actual harvest decision.

## 2. Mandatory prerequisite audit

Before editing code, inspect the actual repository state and determine whether each dependency is implemented—not merely whether its plan file exists.

### Machine70 — Continuous growth research integration
Verify:
- the continuous-growth research manifest and source fingerprints are checked;
- the app can present diagnostic fit information without treating it as a supported prediction;
- the current six-observation / one-chronology limitation is visible;
- DOC outside the observed range does not receive an unsupported RF v1 prediction;
- the existing RF v1 artifacts and inference behavior remain intact.

### Machine71 — Measurement collection and dataset expansion
Verify:
- original six observations are preserved exactly;
- new measurements use an append-only, provenance-aware schema;
- culture identity and sample-range semantics are explicit;
- no synthetic measurements have been added;
- the app does not silently reinterpret a min/max sample range as an average or individual-animal series.

### Machine72 — Harvest outcome evaluation
Verify:
- actual harvest events are represented separately from weight-threshold crossings;
- no harvest predictor is enabled without genuine outcome labels and the required independent-culture validation;
- an ongoing culture has no fabricated harvest outcome;
- unavailable and unreachable states are explicit and machine-readable.

If any dependency is absent, incomplete, failing, or unverifiable:
1. Do not pretend it is implemented.
2. Do not bypass its safeguards.
3. Integrate only the safe UI portions supported by existing verified data.
4. Report the blocker and the exact prerequisite needed.
5. Keep the corresponding section in an unavailable state.

## 3. Protected features and files

Do not modify or regress the following unless a specific change is essential to this plan and is justified in the implementation report:

- ESP32 firmware, sensor acquisition, relay logic, pumps, feeder, aerator, and filter controls;
- Firebase control paths and direct device-control authorization;
- Firebase History records, historical telemetry, or recovery/import logic;
- authentication, roles, admin dashboard, user management, and session handling;
- PDF/Excel farm reports;
- existing navigation outside the Growth feature;
- RF v1 model artifacts, pinned hashes, verification logic, and inference behavior.

Do not delete, rewrite, regenerate, or relabel existing measurement records. Do not run destructive Firebase operations.

## 4. Growth screen information architecture

Inspect the existing `GrowthActivity` and related presentation/service classes first. Reuse current architecture and UI conventions; do not create a parallel Growth screen.

Organize the screen into the following sections where the underlying data and dependencies permit.

### A. Culture overview
Show:
- culture start date: October 1, 2026, only if the existing app's configured/verified value confirms it;
- current DOC calculated using the existing project convention and Philippine local date;
- latest available verified sample date and DOC;
- observed measurement coverage, currently DOC 0–45 if the six-event dataset remains unchanged;
- number of measurement events and number of independent cultures, with the distinction clearly labeled.

Do not display an inferred culture identity as verified. If the data contains only one legacy chronology without a confirmed culture ID, label it as one chronology, not as a verified independent culture.

### B. Observed sample-range history
Present the six existing observations as observed low/high ranges, not means:

| DOC | Date | Observed sample range |
|---:|---|---:|
| 0 | 2026-10-01 | 0.7–1 mg |
| 7 | 2026-10-08 | 10–15 mg |
| 14 | 2026-10-15 | 80–250 mg |
| 21 | 2026-10-22 | 0.6–0.8 g |
| 30 | 2026-10-31 | 0.8–1.0 g |
| 45 | 2026-11-15 | 1.2–1.5 g |

Use the actual dataset as the source of truth at runtime; the table above is a reference for verifying the existing records, not permission to hardcode them into the app.

Each event represents the low/high endpoints among five representative prawns. Do not present the range as the mean weight, a confidence interval, or five individually known weights.

If Machine71 introduces additional genuine events, show them through the canonical dataset and preserve event provenance. Make units consistent and readable without altering stored values.

### C. Research model diagnostics
Only show this section if Machine70 is implemented and its integrity/readiness checks pass.

Display:
- model name and version;
- candidate family (Logistic or Gompertz);
- training observation count and chronology/culture count;
- observed DOC range;
- fit status;
- prediction eligibility status;
- explicit reasons prediction is withheld.

Use wording such as **Research fit diagnostic — not an approved predictor** when no supported predictor exists.

Do not:
- extend the RF v1 model beyond DOC 45;
- display an invented DOC49 sample range;
- turn in-sample RMSE into validation accuracy or prediction uncertainty;
- display a fitted asymptote as a guaranteed maximum biological weight;
- imply that the sigmoid curve is established for this farm's stock.

If charts are used, distinguish measured sample ranges from fitted diagnostic curves using clear legends and labels. Do not visually merge them into one continuous measured series.

### D. Measurement collection
Only enable collection features supported by Machine71.

If measurement entry is available:
- require the sampling date, culture identifier or explicitly marked unresolved legacy identity, sample size, minimum weight, maximum weight, unit, and provenance;
- validate that minimum weight is positive and no greater than maximum weight;
- do not silently convert or infer missing measurements;
- preserve the original observation and append new events rather than overwriting history;
- show a clear save result and validation errors.

If Machine71 is not implemented, show the collection workflow as unavailable or leave the existing behavior unchanged. Do not add a temporary local-only entry flow that appears to persist to Firebase when it does not.

### E. Harvest evaluation
Only enable a prediction or outcome view if Machine72 establishes a supported, independently evaluated predictor.

Keep these concepts separate:
1. observed sample weight range;
2. reference weight bands;
3. modeled threshold-crossing estimate;
4. actual partial or final harvest event;
5. farm/operator harvest decision.

Reference bands are provisional classifications only:
- around 15 g: partial-harvest reference;
- 20–25 g: preferred marketable reference;
- 25–30 g: final-harvest reference.

Do not label these as universal biological thresholds or automatic readiness rules.

If no supported harvest predictor exists:
- show **Harvest estimate unavailable**;
- state the exact blocker, such as no genuine harvest outcomes or insufficient independent-culture validation;
- do not display a countdown, estimated harvest date, days remaining, or progress-to-harvest percentage;
- do not infer a harvest event from a modeled weight curve.

If a fitted model's asymptote is below a target band, represent the target as `unreachable_under_fitted_model` for that candidate fit. Do not invent a crossing date.

## 5. UI state and wording contract

Use explicit states rather than empty values or misleading zeroes:

- `available`: supported value is present;
- `diagnostic_only`: candidate fit exists but is not approved for prediction;
- `insufficient_data`: required observations or independent cultures are missing;
- `outside_observed_range`: requested DOC is beyond the verified measurement range and no approved extrapolation exists;
- `unavailable`: dependency or required evidence is absent;
- `unreachable_under_fitted_model`: candidate fitted curve does not reach the requested target.

User-facing text must explain the reason in plain English. Avoid presenting `0`, `N/A`, or a blank card where the real meaning is that an estimate is not supported.

Do not call a model estimate an actual measurement. Label dates and values with their source and status.

## 6. Data and calculation requirements

- Use one canonical source for culture-day calculation and avoid multiple conflicting DOC calculations.
- Respect the project's established Philippine local-date convention.
- Do not use the device's UTC date as if it were the farm's local date.
- Preserve raw values and provenance.
- Convert units only for display, with correct scaling.
- Keep sample-range endpoints paired within each event.
- Never calculate a mean from only min/max endpoints.
- Do not mix environmental telemetry (temperature, TDS/salinity, turbidity, water level) with prawn-weight target labels.
- Do not use sensor telemetry as a substitute for missing weight measurements or harvest outcomes.
- Do not infer that one chronology equals one independently verified culture.

## 7. Implementation approach

1. Inspect the existing Growth screen, services, data models, layouts, navigation, and tests.
2. Record the actual implementation status of Machine70, Machine71, and Machine72.
3. Identify the existing source of truth for culture start date, current DOC, sample-range events, and model readiness.
4. Define or reuse typed presentation states for each Growth section.
5. Implement the Growth UI using existing project patterns and minimal scoped changes.
6. Add loading, empty, error, unavailable, and diagnostic-only states.
7. Add accessibility labels and ensure charts/values remain understandable without color alone.
8. Keep all Firebase reads scoped and read-only unless a verified Machine71 collection flow explicitly requires a safe append operation.
9. Do not modify firmware or protected features.
10. Run the complete required test suite and inspect the final diff.

## 8. Required tests

Add or update tests for:

### Data presentation
- all six original observations render with correct DOC, date, range, and units;
- min/max endpoints are not shown as mean weights;
- sample size and event semantics are retained;
- new valid events appear without changing prior events;
- missing or unresolved culture identity is not presented as verified.

### Model status
- diagnostic fit is never rendered as an approved prediction;
- DOC 49 remains unavailable to RF v1 if the verified model range ends at DOC45;
- outside-range requests show an explicit reason;
- failed or mismatched model fingerprint fails closed;
- no training RMSE is labeled as validation accuracy or uncertainty.

### Harvest status
- no harvest estimate appears without a supported predictor;
- no harvest date/countdown is inferred from the candidate curve;
- threshold reference bands are not labeled as actual harvest outcomes;
- unreachable target state is displayed correctly when supplied by the model contract;
- an ongoing culture does not acquire a fabricated harvest event.

### Regression
- Growth navigation works;
- existing dashboards and reports still build;
- authentication and role-based access remain unchanged;
- existing device-control UI and Firebase control paths remain unchanged;
- History data is not modified;
- no firmware files are changed.

Run at minimum:
- relevant unit tests;
- all project unit tests;
- Android debug build (`assembleDebug`);
- any existing Python ML tests relevant to the touched model/data contracts.

Report exact commands and pass/fail results. Do not claim tests were run if they were not.

## 9. Acceptance criteria

Machine73 is complete only when:

- the Growth screen accurately distinguishes observations, research diagnostics, predictions, and harvest outcomes;
- all unsupported outputs remain unavailable with clear reasons;
- the six original measured ranges remain unchanged;
- no synthetic weight or harvest data is introduced;
- dependency gaps are explicitly reported rather than bypassed;
- all required tests and the debug build pass, or failures are documented with exact evidence;
- protected features and files remain unchanged;
- the final diff contains only justified, scoped changes.

## 10. Required implementation report

At completion, provide:

1. Machine70 status: implemented / partial / missing, with evidence.
2. Machine71 status: implemented / partial / missing, with evidence.
3. Machine72 status: implemented / partial / missing, with evidence.
4. Files changed and why each was necessary.
5. Growth screen behavior before and after.
6. Data/model/harvest states actually available.
7. Exact test commands and results.
8. Build result.
9. Protected-feature regression checks.
10. Remaining blockers and the next recommended plan.

**Do not report Machine73 as complete if any acceptance criterion is unmet.**
