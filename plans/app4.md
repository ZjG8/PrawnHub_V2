# PrawnHub V2 – Implement Latest Prawn Weight and Ready-for-Harvest Status

Act as a senior Android Java developer. Update the existing PrawnHub V2 application to reflect the latest actual prawn weight measurement and ready-for-harvest condition.

**Project:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## 1. Latest Prawn Weight

Update the Growth module to recognize the latest actual measured prawn weight:

- Minimum weight: 12 g
- Maximum weight: 15 g
- Display: **12–15 g**
- Growth status: **Ready for Harvest**
- Growth estimate: **95–100%**

Display the weight as an individual prawn weight range, not as the total biomass or average weight of the entire pond.

Do not display 100% as the only growth estimate.

## 2. Growth Page

Update the Growth page to show:

- Latest Weight: **12–15 g**
- Status: **Ready for Harvest**
- Growth Estimate: **95–100%**

Use the existing design and components. Avoid adding unnecessary cards or complicated diagnostic information.

## 3. Growth History

Add the latest 12–15 g measurement to Growth History.

Requirements:
- Label the record clearly as the latest measured weight.
- Identify it as a harvest-ready measurement.
- Preserve all previous growth records.
- Do not overwrite the DOC0–DOC59 observations.
- Keep the distinction between measured observations and planned targets.

Do not invent a DOC number or measurement date. Inspect the existing culture start date and use the actual measurement date supplied by the existing data or explicitly configured by the user.

## 4. Farmer Dashboard

Display a visible harvest recommendation when the growth status is Ready for Harvest.

Suggested message:

"Your prawns have reached harvest-ready weight (12–15 g). Please coordinate with the admin to proceed with harvesting."

The farmer should be able to see the recommendation but should not be given admin-only harvest management permissions.

## 5. Admin Dashboard

Display the same harvest-ready recommendation.

Allow the admin to:
- Review the latest weight.
- Review the growth history.
- Record a partial harvest or complete harvest.
- Update the harvest status appropriately.

Clearly distinguish partial harvest from complete harvest.

**Important:** The 12–15 g measurement does not automatically mean the entire pond has been harvested. Do not mark the culture as completely harvested unless the admin explicitly records a complete harvest.

## 6. Growth Estimate Logic

Display the requested 95–100% growth-readiness range.

Important distinctions:
- This percentage should be treated as a harvest-readiness indicator if it is rule-based.
- Do not falsely label it as an ML prediction.
- Do not modify or retrain the existing ML model merely to force the percentage.
- Do not fabricate additional growth measurements.

## 7. Firebase Integration

Inspect the existing Firebase Realtime Database structure before implementing changes.

Use the existing `/growth` structure wherever possible.

Requirements:
- Save the latest weight and harvest-ready status persistently.
- Ensure both admin and farmer dashboards read the same saved state.
- Preserve existing growth history.
- Avoid unnecessary root-level multi-location updates.
- Handle Firebase permission errors properly.
- Do not weaken existing Firebase security rules.
- Do not delete `/ShrimpHub/history` or `/ShrimpHub/feedLogs`.
- Do not modify ESP32 firmware or sensor collection.

Check the existing role and authentication implementation. Admin-only actions must remain admin-only.

## 8. Performance and Stability

The application previously experienced unresponsiveness and a DashboardActivity crash.

Therefore:
- Inspect DashboardActivity and GrowthActivity before making changes.
- Avoid expensive calculations on the Android main thread.
- Avoid duplicate Firebase listeners.
- Remove listeners appropriately in lifecycle methods.
- Avoid unnecessary repeated UI rendering.
- Ensure missing optional views do not cause NullPointerExceptions.
- Do not introduce blocking operations.

Do not solve performance problems by disabling working features.

## 9. Testing

After implementation:

1. Build the application.
2. Run existing unit tests.
3. Open Growth as admin.
4. Open Growth as farmer.
5. Verify the 12–15 g latest weight.
6. Verify Ready for Harvest status.
7. Verify 95–100% growth estimate.
8. Verify Growth History preserves previous records.
9. Verify the farmer dashboard recommendation.
10. Verify the admin dashboard recommendation and harvest management.
11. Verify partial harvest does not incorrectly end the entire culture.
12. Navigate between Dashboard and Growth repeatedly and check for crashes or lag.
13. Confirm Firebase data remains persistent after restarting the app.

## 10. Implementation Restrictions

- Do not redesign the entire application.
- Do not modify unrelated screens.
- Do not change the ESP32 code.
- Do not change sensor thresholds.
- Do not delete existing historical data.
- Do not weaken Firebase security rules.
- Do not introduce fake measurement records.
- Preserve existing working functionality.

Before editing, inspect the current implementation and explain the files that need changes. After editing, provide a summary of the changes, Firebase fields affected, build result, and test results.

Implement only the necessary changes.