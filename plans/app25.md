# CODEX TASK: Correct DOC63 Weight in Growth Activity — PrawnHub V2

## PROJECT
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## OBJECTIVE

Correct the DOC63 measured weight displayed in Growth Activity.

The correct DOC63 measurement is:

- Measurement date: December 3, 2026
- Culture day: DOC63
- Measured individual prawn sample range: **9–11 g**

The previous value of 12–15 g was incorrect and must no longer appear as the DOC63 measurement.

## 1. LATEST WEIGHT

Update the Latest Weight section to display:

**9–11 g**

Also preserve:
- December 3, 2026 measurement date.
- DOC63.
- Existing sample-size display behavior.

Use the actual measurement record where available. Do not hardcode the value into unrelated UI components.

## 2. GROWTH HISTORY

Update the DOC63 entry in Growth History:

- DOC: 63
- Date: December 3, 2026
- Low endpoint: 9 g
- High endpoint: 11 g

Update all associated displays:
- Observed measurement list.
- Low/high measured-range chart.
- Latest observed measurement summary.
- Any measurement coverage or detail text that repeats the previous value.

Preserve the historical DOC measurements:

| DOC | Date | Weight range |
|---|---|---|
| 0 | Oct 1, 2026 | 0.7–1 mg |
| 7 | Oct 8, 2026 | 10–15 mg |
| 14 | Oct 15, 2026 | 80–250 mg |
| 21 | Oct 22, 2026 | 0.6–0.8 g |
| 30 | Oct 31, 2026 | 0.8–1.0 g |
| 37 | Nov 7, 2026 | 1.2–1.5 g |
| 45 | Nov 15, 2026 | 2.5–3.0 g |
| 52 | Nov 22, 2026 | 3.5–5.5 g |
| 59 | Nov 29, 2026 | 6.0–9.0 g |
| 63 | Dec 3, 2026 | **9–11 g** |

DOC42 must remain excluded.

## 3. DATA ACCURACY

- Treat these as measured individual prawn sample ranges.
- Do not label them as pond-wide average weight.
- Do not calculate total pond biomass from these ranges.
- Do not invent a DOC63 sample count.
- Preserve existing sample counts for other measurements.
- Do not change unrelated historical measurements.

## 4. ML AND PREDICTION SAFETY

Do not silently change the ML model or claim that the model predicted 9–11 g.

The corrected DOC63 value is an actual measured observation, not an ML prediction.

If Growth Activity uses a separate bundled dataset or model output, inspect how the observed measurement and prediction data are separated. Ensure the corrected observation is displayed as measured data without misrepresenting the model.

Do not expand the model's validated DOC range or change its evaluation metrics as part of this task.

## 5. STRICT CHANGE SCOPE

Inspect the existing implementation first.

Only modify files directly necessary for the DOC63 correction in Growth Activity, such as:
- GrowthActivity.java
- Growth Activity-specific data/assets, if required.
- Growth Activity-specific chart or display helpers, if required.

Do not modify:
- HistoryActivity.
- ReportsActivity.
- DashboardActivity.
- AdminDashboardActivity.
- LoginActivity.
- RoleSelectionActivity.
- SettingsActivity.
- ManageUsersActivity.
- ESP32 firmware.
- Firebase rules.
- Unrelated Firebase records.
- Feeding automation.
- Other app screens.

Do not overwrite uncommitted changes or perform unrelated refactoring.

## 6. TESTING

Verify:
1. Latest Weight displays 9–11 g.
2. Date and DOC display December 3, 2026 · DOC63.
3. Growth History displays 9–11 g for DOC63.
4. The chart uses 9 g as the low endpoint and 11 g as the high endpoint.
5. DOC59 remains 6.0–9.0 g.
6. DOC42 remains excluded.
7. No stale 12–15 g DOC63 value remains in the active Growth Activity measurement display.
8. Other Growth Activity sections and culture controls remain unchanged.

Run:
- `assembleDebug`
- `git diff --check`

Inspect the final Git diff.

## 7. FINAL RESPONSE

Report:
- Files modified.
- Where the DOC63 measurement was corrected.
- Whether the chart and latest-weight display use the corrected values.
- Whether any separate dataset or prediction still contains the old value.
- Build and test results.

## FINAL STRICT RULE

This is a correction to one measured observation: DOC63 = 9–11 g.

Do not redesign Growth Activity or modify unrelated features.