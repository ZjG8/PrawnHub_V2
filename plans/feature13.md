Fix historical date filtering and retrieval in PrawnHub V2.

Project:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

### Confirmed problem

- Older records exist in Firebase under `/ShrimpHub/history`.
- The History screen initially retrieves records using `orderByChild("timestamp").limitToLast(100)`.
- The app can successfully parse and display records.
- Selecting an older date range cannot find records that exist in Firebase but have not yet been loaded.
- Firebase history contains more than 30,000 records.

### Task 1: Inspect the current implementation

Inspect:
- HistoryActivity.java
- HistoryTime.java
- HistoryAdapter.java
- Firebase History repository/query implementation.
- Date and time filter handling.

Determine whether date filtering happens before or after pagination and whether it only searches the currently loaded records.

### Task 2: Correct historical retrieval

Implement date-range-aware Firebase retrieval.

Requirements:

1. Convert the selected start and end dates into Unix epoch boundaries using `Asia/Manila`.
2. Retrieve records belonging to the selected date range directly from Firebase where practical.
3. Support pagination in batches of 100 records.
4. Retrieve older pages until the selected date range has been covered.
5. Use timestamp and Firebase push ID together for stable pagination.
6. Prevent duplicate records when pages overlap.
7. Do not stop loading merely because the first 100 records contain no matching records.
8. Ensure the selected date range is applied to the complete retrieved range, not just the newest page.
9. Preserve the Show All History behavior.
10. Preserve sensor filters, graph analytics, and existing History item design.

### Task 3: Correct timezone handling

Use `Asia/Manila` consistently for date filter boundaries and displayed timestamps.

Investigate the existing 8-hour ESP32 timestamp offset.

Important:
- Do not blindly subtract eight hours from all existing Firebase timestamps.
- Do not modify or delete historical Firebase records.
- Determine whether legacy records need a documented compatibility conversion.
- Keep future timestamp corrections separate from historical data recovery.

### Task 4: Performance and safety

- Load records in batches of 100.
- Avoid loading all 30,000+ records into memory at once.
- Cancel or invalidate outdated requests when the user changes the date range.
- Prevent older asynchronous requests from overwriting newer filter results.
- Preserve existing Firebase schema and push IDs.

### Verification

Test:
- A recent date range.
- An older date range where records exist in Firebase.
- A date range crossing midnight.
- A range with more than 100 records.
- Show All History.
- Sensor filters and graph analytics.

Build and test the project.

Report the exact root cause, files changed, and verification results. Do not claim historical retrieval works based only on successful Firebase reads; verify that the selected older dates actually appear in the History screen.

### Implementation report (2026-11-20)

**Root cause:** the History screen fetched only the newest 100 records ordered by `timestamp`, then applied the selected date filter to that in-memory subset. Records outside that page could never appear, regardless of whether they existed in Firebase.

**Changes made:**

- `HistoryActivity.java` now builds date-bounded Firebase range queries and pages each query in batches of 100, continuing until the selected interval is exhausted. It handles the `timestamp` field and the legacy `time` field, deduplicates by Firebase record key, and uses the timestamp plus push ID as the pagination cursor. Existing Show All paging, sensor selection, and chart generation are retained. In-flight reads are canceled and generation checks reject stale callbacks and render jobs.
- `HistoryRangeQuery.java` builds range windows for supported numeric and legacy string timestamp representations.
- `HistoryTime.java` converts date-picker selections and filter boundaries using `Asia/Manila`; stored numeric timestamps are not shifted speculatively.
- `HistoryRangeQueryTest.java` and `HistoryTimeTest.java` cover range construction and Manila boundary conversions.
- `firebase/database.rules.json` adds the `time` index used by the compatibility query alongside the existing `timestamp` index.

**ESP32 offset investigation:** firmware obtains Unix time from the RTC's `unixtime()` value. Because the RTC stores wall-clock fields without timezone metadata, a clock set to Manila local time and then interpreted as UTC can produce an eight-hour offset. Existing numeric records do not carry enough provenance to distinguish that case from correct UTC epochs, so this change does not mutate historical records or apply a blanket correction. Correcting device timestamp production should be handled separately.

**Verification:** `testDebugUnitTest assembleDebug` completed successfully, `git diff --check` passed, Firebase rules JSON parsed successfully, and the debug APK installed on the Android emulator. An emulator query for November 19, 2026, issued Manila-day bounds and paged timestamp results in 100-row batches; logs showed 199 unique records after overlapping pages were deduplicated. The emulator returned to Dashboard during final UI inspection, so the selected older dates were not confirmed as visible in the History list. Recent range, midnight-crossing, Show All, sensor-filter, and chart behavior were not separately exercised end-to-end in this run.
