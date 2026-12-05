Update the PrawnHub V2 Growth page, Growth History, Farmer Dashboard, and Admin Dashboard to reflect the partial harvest and ready-for-harvest status.

**1. Growth Page**
- Display the growth status as "Ready for Harvest".
- Display the growth estimate as 95–100%, not a fixed 100%.
- Update Latest Weight to show **12–15 g (Partial Harvest)**.
- Make the partial harvest weight clearly distinguishable from previous growth measurements.
- Do not present the 12–15 g range as a whole-pond average.

**2. Growth History**
- Include the partial harvest record with a weight range of 12–15 g.
- Label it clearly as "Partial Harvest".
- Ensure the history references the 12–15 g range consistently.
- Preserve all previous growth records and their original values.
- Do not overwrite earlier measurements.

**3. Farmer Dashboard**
- Display a recommendation indicating that the prawns are ready for harvest.
- Suggested message: "Your prawns are ready for harvest. Please coordinate with the admin to proceed."
- Make the recommendation visible and understandable to farmers.

**4. Admin Dashboard**
- Display a harvest recommendation when the culture reaches the ready-for-harvest state.
- Allow the admin to review and manage the harvest.
- Clearly distinguish partial harvest from complete harvest.
- Do not automatically mark the entire culture as harvested when only a partial harvest is recorded.

**5. Growth Estimate**
- Display the requested 95–100% range.
- Do not display 100% as the sole growth estimate.
- Do not claim this percentage is an ML prediction unless it is actually produced by a validated model. Treat it as a growth-readiness indicator if it is rule-based.

**6. Firebase and Data Integrity**
- Inspect the existing `/growth` structure and current GrowthActivity implementation before making changes.
- Reuse the existing Firebase structure wherever possible.
- Preserve previous growth records, sensor history, and feeder logs.
- Do not modify ESP32 firmware, sensor collection, or unrelated application features.
- Do not weaken Firebase security rules or introduce unrestricted writes.
- Ensure partial harvest records persist after closing and reopening the app.
- Ensure farmer and admin dashboards display consistent information from the same saved growth state.

**7. Testing**
- Test the Growth page, Growth History, Farmer Dashboard, and Admin Dashboard.
- Verify that partial harvest does not accidentally end the remaining culture.
- Verify that the 12–15 g range and 95–100% estimate display consistently.
- Run the existing unit tests and build the application.

Before implementation, inspect the existing code and explain any required Firebase data structure changes. Avoid unnecessary refactoring or changes outside this scope.