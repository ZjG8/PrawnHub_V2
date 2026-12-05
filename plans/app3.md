Fix the PrawnHub V2 DashboardActivity crash using the Logcat evidence below.

**Confirmed error:**

`FATAL EXCEPTION: main`

`java.lang.NullPointerException: Attempt to invoke virtual method 'void android.widget.TextView.setText(java.lang.CharSequence)' on a null object reference`

Location:
- `DashboardActivity.java:133` — inside `renderForecast()`
- `DashboardActivity.java:128` — Firebase `onDataChange()` calls `renderForecast()`

**Required investigation and fixes:**

1. Inspect the complete `DashboardActivity.java`, especially:
   - `renderForecast()`
   - The Firebase listener around line 128
   - All TextView declarations and `findViewById()` calls related to forecast display
   - The dashboard XML layout currently used by `DashboardActivity`.

2. Identify exactly which TextView is null and why.

3. Check whether its ID exists in the active dashboard layout and whether it is initialized after `setContentView()`.

4. Fix the actual cause. Do not simply hide the error by removing `renderForecast()` or disabling Firebase listeners.

5. Add appropriate null-safe handling for optional forecast views, while ensuring required dashboard views are initialized correctly.

6. Check whether recent Growth page changes accidentally modified shared dashboard layouts, view IDs, or dashboard initialization.

7. Review Firebase listener lifecycle and prevent unnecessary duplicate listeners or repeated rendering that could contribute to lag.

**Strict preservation requirements:**
- Keep the existing Dashboard design and working features.
- Preserve the Ready for Harvest recommendation.
- Preserve the 95–100% growth estimate.
- Preserve the 12–15 g Partial Harvest display and Growth History.
- Preserve farmer and admin dashboard behavior.
- Do not modify ESP32 firmware, sensor history, feed logs, or Firebase security rules.
- Do not perform unrelated refactoring.

**Verification:**
- Run the app as admin and farmer.
- Open Dashboard and confirm it does not crash.
- Confirm Firebase data updates do not cause a NullPointerException.
- Navigate between Dashboard and Growth several times.
- Check that listeners are not duplicated.
- Run unit tests and build the application.

Report the exact null TextView, the root cause, the files changed, and the test results.