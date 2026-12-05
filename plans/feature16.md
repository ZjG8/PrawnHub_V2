Fix the exact Date & Time Range filtering in PrawnHub V2.

Project:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

### Confirmed issue

Selected filter:
- Start: November 9, 2026, 02:51 PM
- End: November 20, 2026, 02:51 AM

But the History List displays:
- November 9, 2026, 12:21 AM

This record is earlier than the selected start time and should be excluded if its underlying timestamp is accurate.

### Task 1: Inspect date-time filtering

Inspect:
- HistoryActivity.java
- HistoryTime.java
- Firebase history retrieval and pagination.
- Date and time picker implementations.
- HistoryAdapter.java.

Identify whether the application:
- Compares only calendar dates instead of exact timestamps.
- Incorrectly converts 12-hour AM/PM values.
- Uses incorrect timezone conversion.
- Mixes Unix seconds and milliseconds.
- Applies the date filter before retrieving all relevant records.
- Uses incorrect start or end boundaries.

### Task 2: Correct exact timestamp boundaries

Use `Asia/Manila` consistently.

Convert the selected values into exact Unix millisecond boundaries.

The filter must enforce:

recordTimestamp >= startTimestamp AND recordTimestamp <= endTimestamp

Do not compare only the date portion.

Ensure:
- 02:51 PM is interpreted as 14:51.
- 02:51 AM is interpreted as 02:51.
- AM/PM is preserved correctly.
- Seconds and milliseconds are handled consistently.
- Records outside the selected range are excluded.

### Task 3: Firebase retrieval and pagination

Ensure Firebase retrieval covers the entire selected range, including records older than the latest 100.

Do not stop pagination before reaching the selected start boundary.

Prevent duplicate records and stale asynchronous requests from overwriting newer filter results.

### Task 4: Diagnostics

Log:
- Selected start and end date-time strings.
- Parsed start and end timestamps.
- Start and end timestamps formatted in Asia/Manila.
- Raw Firebase timestamp for each returned record.
- Converted record timestamp.
- Whether each record passes or fails the exact range comparison.

### Preservation requirements

- Do not modify historical Firebase records.
- Do not blindly subtract eight hours.
- Preserve existing History List design.
- Preserve sensor filters, graphs, pagination, and Show All History.
- Do not modify unrelated ESP32 functionality or Firebase rules.

### Verification

Test:
1. November 9, 2026, 02:51 PM to November 20, 2026, 02:51 AM.
2. A record immediately before the start boundary.
3. A record exactly at the start boundary.
4. A record immediately after the start boundary.
5. A record exactly at the end boundary.
6. A record immediately after the end boundary.

Build and test the project. Report the exact root cause and files changed.

### Implementation report (2026-11-20)

**Root cause:** `HistoryActivity.reload()` and `render()` converted the selected start/end calendar instants with `filterBoundaryMillis()`. That helper intentionally resets the time to the beginning or end of the selected calendar day, so a selected start of November 9 at 2:51 PM became midnight and earlier records such as 12:21 AM passed the final filter. The date and time pickers preserve the 24-hour hour returned by `MaterialTimePicker`; AM/PM conversion was not the cause. `HistoryTime.parseMillis()` distinguishes numeric seconds from milliseconds, and the Manila timezone conversion was already correct.

**Changes:**

- `HistoryActivity.java` now uses the selected Manila calendar instants directly for Firebase range construction and final History List/chart filtering. The existing picker supplies a start boundary at `HH:mm:00.000` and an inclusive end boundary at `HH:mm:59.999` for the chosen minute. Range comparisons are inclusive.
- Added diagnostics for selected local strings, exact start/end epoch milliseconds, Manila-formatted boundaries, and each rendered row's raw timestamp, converted milliseconds, and range pass/fail result.
- `HistoryTime.java` now exposes the inclusive range predicate used by list and chart filtering.
- `HistoryTimeTest.java` covers the requested Nov 9 2:51 PM to Nov 20 2:51 AM interval and values one millisecond before/at/after both boundaries, plus 12-hour labels and Manila conversion.
- Retrieval still uses direct range queries with 100-record paging, stable timestamp/key cursors, and deduplication. Historical records are not changed.

**Verification:** `testDebugUnitTest assembleDebug` succeeded, including all 93 unit tests. `git diff --check` passed. The tests cover exact boundary inclusion and exclusion; no live Firebase dataset was changed or used for this verification.
