# PrawnHub V2: Fix History Apply Filter Returning to Dashboard

Project:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Problem

When I open History, select a date/time range, and tap **Apply Filter**, the application starts searching/loading Firebase history records. Instead of displaying the filtered results, the app returns to the Dashboard.

This is still happening despite previous History loading and performance fixes.

**Main objective:** Keep the user on the History screen while Firebase records are retrieved and processed. Display the filtered results without freezing, crashing, or unexpectedly navigating to Dashboard.

## 1. Find the actual cause

Inspect the complete Apply Filter execution flow.

Check:

- `HistoryActivity` and its lifecycle methods.
- Apply Filter button click listener.
- Firebase history query and pagination callbacks.
- Background threads, executors, handlers, and coroutines, if used.
- RecyclerView adapter updates.
- Graph initialization and updates.
- Navigation to Dashboard.
- Any calls to `finish()`, `finishAffinity()`, `startActivity()`, or `onBackPressed()`.
- Exception handling and loading-state management.

Search the project for every location that can navigate from History to Dashboard.

Determine whether the History Activity:
1. Crashes because of an exception.
2. Calls `finish()` unexpectedly.
3. Is recreated because of an Activity or navigation lifecycle issue.
4. Triggers Dashboard navigation from a Firebase callback.
5. Becomes unresponsive during processing and is terminated.
6. Encounters another identifiable problem.

Do not guess. Inspect Logcat and identify the actual cause.

## 2. Fix Apply Filter

When the user taps Apply Filter:

1. Validate the selected start and end dates.
2. Keep the user on History.
3. Start the Firebase query asynchronously.
4. Show a loading indicator.
5. Retrieve only records within the selected date/time range.
6. Process and filter records off the main thread.
7. Update the History List and graphs on the main thread.
8. Hide the loading indicator after processing finishes.

Do not navigate to Dashboard when:
- Firebase is loading.
- A query returns no records.
- A Firebase request fails.
- A page finishes loading.
- An exception occurs during record processing.

Display an appropriate empty state or error message instead.

## 3. Fix loading and request management

- Prevent multiple simultaneous requests caused by repeated Apply Filter taps.
- Cancel or ignore obsolete requests when a new filter is applied.
- Prevent callbacks from an older request from replacing newer results.
- Avoid blocking the Android main thread.
- Avoid repeatedly rebuilding the entire RecyclerView and graphs for every individual record.
- Ensure loading indicators are properly dismissed on success, empty results, and failure.
- Do not silently swallow exceptions.

## 4. Preserve existing functionality

Do not remove or break:

- Start Date & Time and End Date & Time pickers.
- Apply Filter.
- Show All History.
- All Sensors and individual sensor filters.
- Firebase pagination.
- Older historical records.
- History List.
- Graph Analytics.
- Timestamp display and Asia/Manila timezone handling.
- Existing farmer and admin navigation.

Do not modify Firebase history records, database rules, database structure, or ESP32 firmware.

Preserve unrelated code changes and uncommitted workspace modifications.

## 5. Verify the actual fix

Test the following:

1. Open Dashboard.
2. Navigate to History.
3. Select November 13, 2026, as the date range.
4. Tap Apply Filter.
5. Wait for Firebase loading to finish.
6. Confirm History remains open and displays the filtered records.
7. Apply another date range.
8. Tap Show All History.
9. Test an empty date range.
10. Test a Firebase loading failure.

Check Logcat for:
- `FATAL EXCEPTION`
- `AndroidRuntime`
- `ANR`
- `ActivityTaskManager`
- `HistoryActivity`
- Firebase query errors

Confirm that no unexpected Dashboard navigation occurs during History loading.

## 6. Report the results

Tell me:
- The exact root cause of returning to Dashboard.
- The files and methods changed.
- Whether an Activity crash, unexpected navigation, or ANR was responsible.
- The Logcat evidence supporting the diagnosis.
- Whether the November 13 filter test succeeded.
- Build and test results.

Do not simply hide the error, suppress exceptions, or force the History screen to remain open while its actual failure continues. Fix the underlying cause.