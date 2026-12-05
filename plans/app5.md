# PrawnHub V2 – Correct DOC63 Latest Weight and Partial Harvest Implementation

Act as a senior Android Java developer. Fix the existing Growth module because the application still displays the old DOC59 weight of 6.0–9.0 g instead of the latest DOC63 measurement of 12–15 g.

Project:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## 1. Correct Growth Measurement Timeline

Use the following verified growth records:

| DOC | Weight | Classification |
|---|---|---|
| DOC0 | 0.7–1 mg | Previous measurement |
| DOC7 | 10–15 mg | Previous measurement |
| DOC14 | 80–250 mg | Previous measurement |
| DOC21 | 0.6–0.8 g | Previous measurement |
| DOC30 | 0.8–1.0 g | Previous measurement |
| DOC37 | 1.2–1.5 g | Previous measurement |
| DOC45 | 2.5–3.0 g | Previous measurement |
| DOC52 | 3.5–5.5 g | Previous measurement |
| DOC59 | 6.0–9.0 g | Previous measurement |
| **DOC63** | **12–15 g** | **Ready for Partial Harvest** |

Culture start date: October 1, 2026.

DOC63 corresponds to December 3, 2026.

The DOC63 weight of 12–15 g is the latest actual farm measurement supplied by the user.

Do not remove or overwrite previous observations.

## 2. Fix the Latest Weight Selection

Investigate why the application continues displaying DOC59 (6.0–9.0 g).

Inspect:
- GrowthActivity.java
- Growth data repository or helper classes
- ML prediction and measurement selection logic
- Growth History adapter
- Firebase `/growth` data
- Any hardcoded DOC59 or 6.0–9.0 g values
- Any logic that selects the latest available measurement

Fix the underlying source of the stale value.

Requirements:
- DOC63 must be recognized as the newest measurement.
- Latest Weight must display **12–15 g**.
- Latest DOC must display **DOC63**.
- The application must not continue selecting DOC59 as the latest record.
- Do not let an older ML prediction override a newer actual measurement.
- Actual measured records must take priority over model estimates when displaying the latest measured weight.

Do not simply change a TextView's text while leaving the underlying data unchanged.

## 3. Growth Page

Display:

- Latest DOC: DOC63
- Latest Weight: 12–15 g
- Growth Status: Ready for Harvest
- Growth Estimate: 95–100%
- Harvest Classification: Partial Harvest

Use the existing UI design. Avoid unnecessary new cards.

The 95–100% value is a harvest-readiness indicator, not an independently validated ML prediction.

## 4. Growth History

Add DOC63 as the newest growth history record:

- DOC: 63
- Date: December 3, 2026
- Weight: 12–15 g
- Status: Ready for Partial Harvest

Keep DOC59 and all earlier measurements unchanged.

Display the newest record first if that matches the existing history ordering.

Do not duplicate DOC63 when the page reloads.

## 5. Farmer Dashboard

Display a harvest recommendation:

"Your prawns have reached harvest-ready weight (12–15 g) at DOC63. Please coordinate with the admin for partial harvesting."

The farmer can view the recommendation but must not receive admin-only harvest permissions.

## 6. Admin Dashboard

Display:

- Ready for Partial Harvest
- DOC63
- Latest Weight: 12–15 g
- Growth Estimate: 95–100%

Allow the admin to review and record the partial harvest.

Do not automatically mark the entire culture as completely harvested.

The remaining prawns must be allowed to continue growing if the admin records only a partial harvest.

## 7. Firebase Data

Inspect the existing `/growth` structure and preserve its schema wherever possible.

Requirements:
- Persist DOC63 and its 12–15 g measurement.
- Persist the harvest-readiness status.
- Make Growth, Growth History, Farmer Dashboard, and Admin Dashboard use the same source of truth.
- Preserve previous growth records.
- Avoid unnecessary root-level multi-location updates.
- Do not weaken Firebase Rules.
- Do not delete sensor history or feeder logs.
- Do not modify ESP32 firmware.

Check that authenticated admin writes satisfy the existing Firebase `/growth` security requirements.

## 8. ML and Measurement Separation

Do not treat DOC63 as an ML-generated prediction.

It is an actual farm measurement provided by the user.

Keep the distinction between:
- Actual measured weights
- ML-estimated weights
- Harvest-readiness status

Do not retrain or alter the ML model just to force the latest displayed weight.

## 9. Performance and Stability

The application previously experienced DashboardActivity crashes and unresponsiveness.

Check:
- Duplicate Firebase listeners
- Main-thread blocking
- Repeated Growth History rendering
- Expensive calculations
- Null TextView references
- Lifecycle cleanup

Do not remove working features to hide performance problems.

## 10. Verification

After implementation:

1. Verify DOC63 is the newest record.
2. Verify Latest Weight displays 12–15 g, not 6.0–9.0 g.
3. Verify DOC59 remains in Growth History.
4. Verify DOC63 appears exactly once.
5. Verify Ready for Harvest appears on the Growth page.
6. Verify the 95–100% estimate.
7. Verify farmer harvest recommendations.
8. Verify admin partial-harvest management.
9. Verify partial harvest does not terminate the entire culture.
10. Verify data persists after app restart.
11. Run unit tests and build the APK.

Report the exact reason DOC59 was still being displayed, the files modified, Firebase fields changed, and test results.

Implement the necessary changes without redesigning the application or modifying unrelated features.