# PrawnHub V2 — Update Growth Page to Latest Verified Measurement DOC63

Act as a senior Android Java developer. Update the existing PrawnHub V2 Growth page to recognize DOC63 (December 3, 2026) as the latest verified individual prawn weight measurement.

**Project directory:**
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

Use the current Growth Page text-based diagram and existing implementation as the source of architectural guidance. Do not redesign the page.

## 1. Add the Latest Verified Growth Measurement

Add this record to the verified bundled growth measurement history:

| Field | Value |
|---|---|
| DOC | 63 |
| Measurement date | December 3, 2026 |
| Lower weight | 12.0 g |
| Upper weight | 15.0 g |
| Display | 12–15 g |
| Classification | Actual verified farm measurement |
| Harvest readiness | Ready for Partial Harvest |

This is an actual individual prawn sample-weight range supplied by the farm. Do not describe it as a pond-wide average, total biomass, or ML-generated estimate.

## 2. Preserve Previous Verified Measurements

Keep all existing records unchanged:

| DOC | Date | Weight |
|---|---|---|
| DOC0 | October 1, 2026 | 0.7–1 mg |
| DOC7 | October 8, 2026 | 10–15 mg |
| DOC14 | October 15, 2026 | 80–250 mg |
| DOC21 | October 22, 2026 | 0.6–0.8 g |
| DOC30 | October 31, 2026 | 0.8–1.0 g |
| DOC37 | November 7, 2026 | 1.2–1.5 g |
| DOC45 | November 15, 2026 | 2.5–3.0 g |
| DOC52 | November 22, 2026 | 3.5–5.5 g |
| DOC59 | November 29, 2026 | 6.0–9.0 g |
| **DOC63** | **December 3, 2026** | **12–15 g** |

Do not invent DOC60, DOC61, or DOC62 measurements.

## 3. Update Latest Weight Section

The Latest Weight section must display:

**12–15 g**

`December 3, 2026 · DOC63`

Use the existing sample-size field only if a verified sample count is available. Do not invent a sample count.

DOC63 must be selected as the latest verified measurement, not DOC59.

Inspect the measurement loader, comparator, sorting, and latest-record selection logic. Fix the underlying source rather than changing only the displayed TextView.

## 4. Update Growth History and Chart

Update the observed sample-range history to include DOC63.

Requirements:
- Show DOC63 as the newest measurement.
- Preserve DOC59 and all earlier observations.
- Plot the lower endpoint as 12.0 g and upper endpoint as 15.0 g.
- Keep the existing chart style and axes readable.
- Ensure the latest verified sample label references DOC63.
- Prevent duplicate DOC63 records.
- Ensure chart data and displayed latest weight use the same measurement source.

## 5. Update Growth Estimate Section

Display:

- Status: **Ready for Partial Harvest**
- Latest measured range: **12–15 g**
- Date: **December 3, 2026**
- DOC: **63**

For the progress bar:
- Preserve the existing 20 g display benchmark unless the existing implementation has a documented reason to change it.
- Recalculate the displayed progress from the DOC63 measurement.
- Do not confuse benchmark progress with biological maturity or validated harvest probability.

If the requested 95–100% value is displayed, label it as a harvest-readiness indicator, not an ML prediction. Do not calculate or claim a scientifically validated probability from the 20 g benchmark.

## 6. Possible Harvest Section

Update the status to:

**Ready for Partial Harvest**

Show the latest verified measurement, 12–15 g at DOC63.

Keep actual harvest prediction unavailable unless a validated predictor and independent validation data exist.

Do not present the readiness status as an ML-generated harvest date or prediction.

## 7. Culture Information and Growth Stage

Use the existing culture start date:

October 1, 2026.

For December 3, 2026, the culture age is DOC63.

Update the DOC display to DOC63 and ensure the culture stage uses the correct elapsed-day calculation.

Keep growth stage provisional and separate from harvest readiness.

## 8. Firebase and Harvest State

Inspect the existing `/growth` structure and current `GrowthActivity` listener.

Keep these concepts separate:

- Verified bundled measurement history: actual weight observations.
- Firebase `/growth`: active culture information, latest measurement metadata, and harvest records.

If the app already stores `latest_measurement` in Firebase, ensure it is consistent with DOC63. Do not create duplicate or conflicting sources of truth.

Partial harvest must:
- Add an actual harvest event only when the admin records it.
- Keep the culture active if some prawns remain.
- Preserve previous growth measurements.

Do not automatically mark the entire culture as harvested just because it is ready for partial harvest.

Do not weaken Firebase Rules or modify ESP32 firmware.

## 9. Preserve Other Growth Page Sections

Keep the existing functionality for:
- Water conditions
- Farm advice
- Water trend
- Sensor evidence counts
- Feeder log counts
- Culture actions
- Admin-only measurement controls
- Partial harvest and complete harvest actions
- Reset Culture

Do not invent sensor readings, feeding events, sample counts, or ML predictions.

## 10. Testing and Verification

After implementation:

1. Verify Latest Weight displays 12–15 g.
2. Verify December 3, 2026 and DOC63.
3. Verify DOC59 remains in historical records.
4. Verify DOC63 appears exactly once.
5. Verify Growth History includes the 12–15 g range.
6. Verify the chart includes the 12.0 g lower endpoint and 15.0 g upper endpoint.
7. Verify the Growth Estimate and Possible Harvest sections show Ready for Partial Harvest.
8. Verify DOC calculation and culture stage.
9. Verify data remains consistent after closing and reopening the app.
10. Verify partial harvest does not automatically complete the culture.
11. Run existing unit tests and build the APK.

The application previously experienced lag and DashboardActivity crashes. Avoid duplicate Firebase listeners, main-thread blocking, and unnecessary chart reconstruction.

## 11. Final Report

Explain:
- Which bundled asset or Java data source was updated.
- Why DOC59 was previously selected.
- How DOC63 becomes the latest verified measurement.
- Which Growth page sections now use DOC63.
- Whether Firebase metadata required an update.
- Build and unit test results.

Implement only the necessary changes. Preserve the current Growth page design and unrelated features.