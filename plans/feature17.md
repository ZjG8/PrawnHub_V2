Fix the lagging and Application Not Responding (ANR) issue when selecting date ranges in PrawnHub V2.

Project:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

### Reported problem

When selecting November 13, 2026, or other older dates in the History Date & Time Range, the application becomes extremely laggy or stops responding.

The Firebase History database contains more than 30,000 historical records.

The app already supports:
- Firebase historical retrieval.
- Pagination.
- Exact date and time filtering.
- Sensor filtering.
- History List.
- Graph Analytics.

Preserve these features.

### Task 1: Identify the performance bottleneck

Inspect:
- HistoryActivity.java
- HistoryTime.java
- HistoryAdapter.java
- Firebase history repository/query implementation.
- History screen XML layouts.
- Graph and chart update methods.

Investigate whether:
1. Firebase reads are performed on the main thread.
2. Timestamp parsing happens on the main thread.
3. Large collections are filtered or sorted on the main thread.
4. Graph datasets are repeatedly rebuilt.
5. RecyclerView updates trigger expensive full refreshes.
6. Multiple Firebase requests run simultaneously.
7. Date picker changes trigger unnecessary Firebase requests before Apply Filter.
8. Old asynchronous requests continue running after the user selects another date range.
9. Pagination retrieves excessive records outside the requested date range.
10. Large nested loops or repeated conversions cause unnecessary processing.

Add diagnostic timing logs to identify which operation consumes the most time.

### Task 2: Optimize Firebase retrieval

Use Firebase query boundaries to retrieve only records relevant to the selected date range whenever possible.

Requirements:
- Use `orderByChild("timestamp")`.
- Apply exact start and end Unix timestamp boundaries.
- Use Asia/Manila when converting selected dates into epoch boundaries.
- Preserve stable pagination using timestamp and Firebase push ID.
- Retrieve older pages only when necessary.
- Do not retrieve the entire 30,000+ record history for every date-filter operation.
- Prevent duplicate records across pages.

Do not compromise historical completeness.

### Task 3: Move expensive operations off the main thread

Perform these operations in a background executor:
- Firebase result processing.
- Timestamp conversion.
- Record parsing.
- Duplicate detection.
- Date and sensor filtering.
- Sorting.
- Graph dataset preparation.

Only update UI components on the main thread.

Keep the application responsive while records are being retrieved.

### Task 4: Improve request management

- Date selection alone should not trigger repeated database reads.
- Execute filtering when the user presses Apply Filter.
- Prevent outdated requests from replacing results for a newer date range.
- Cancel or invalidate obsolete requests when possible.
- Prevent multiple simultaneous requests for the same filter.
- Show a loading indicator while processing.
- Keep existing records visible until the new filtered result is ready.

### Task 5: Optimize RecyclerView and Graph Analytics

- Avoid unnecessary `notifyDataSetChanged()` calls.
- Use DiffUtil or the existing ListAdapter implementation if appropriate.
- Avoid rebuilding unchanged graph datasets.
- Avoid repeatedly parsing the same timestamps.
- Keep scrolling smooth.
- Preserve all sensor readings and their correct timestamps.

### Task 6: Preserve existing functionality

Do not:
- Delete or rewrite Firebase records.
- Reduce historical retrieval coverage.
- Remove pagination.
- Change Firebase rules.
- Change the Firebase database schema.
- Blindly subtract eight hours from timestamps.
- Modify unrelated ESP32 functionality.
- Remove existing History screen features.

Preserve unrelated workspace modifications and uncommitted files.

### Verification

Test the following date ranges:
1. November 9–20, 2026.
2. November 13, 2026.
3. A recent one-day range.
4. A range containing more than 100 records.
5. Show All History.

Verify:
- No ANR or UI freezing.
- Exact date and time filtering.
- Correct Asia/Manila timestamps.
- No missing or duplicated records.
- Pagination still works.
- Graphs and sensor filters remain correct.

Build and run the available tests.

Report:
- Exact cause of the lag.
- Files changed.
- Operations moved to background execution.
- Firebase records retrieved per query.
- Before-and-after processing times, if measurable.
- Build and test results.

### Implementation report (2026-11-20)

**Cause:** range loading issued several bounded compatibility queries and called `render()` after every page. Each render copied and reparsed all accumulated timestamps, filtered and sorted the growing list, rebuilt graph points/datasets, and submitted a new list. In addition, `mergeRecords()` sorted the complete accumulated collections on the main thread after each response. Across many 100-row pages this repeated work grows with every page and can stall the UI even though Firebase reads and snapshot parsing were asynchronous.

**Changes:**

- `HistoryActivity.java` no longer clears the visible ListAdapter when a new filter starts. It leaves the previous rows and graphs visible while the new range loads. Range results are rendered once after all query windows finish, instead of after each page. The existing 100-row Firebase page size and four-request concurrency cap remain.
- Snapshot parsing and timestamp conversion remain on the single background executor. Duplicate detection and merging now run there too. Date/sensor filtering, sorting, list snapshot copying, and graph point preparation run in the worker. The main thread updates widgets and submits the finished list only.
- `HistoryItem.java` caches the parsed epoch milliseconds so filtering, sorting, and adapter binding do not repeatedly parse the same timestamp. `HistoryAdapter.java` formats that cached instant.
- `HistoryActivity.java` skips rebuilding graph datasets when their points have not changed. Date picker selection does not issue reads; Apply Filter starts a new generation, removes pending listeners, and stale worker results are discarded.
- Added timing/volume diagnostics for Firebase read duration and rows per query, page parse duration, dedup/merge duration, snapshot copy duration, filter/sort/graph duration, and graph preparation. Per-record exact-boundary diagnostics remain available at debug log level.

**Retrieval volume:** each Firebase query returns at most 100 rows. A selected range continues paging each applicable timestamp-format window until exhausted, with up to four requests active; compatibility windows may overlap and record keys deduplicate overlap. No overall record count was captured from a live database during this implementation, so there is no measured count per selected date range.

**Performance measurements:** no before/after emulator timing was available. The new log timings make Firebase wait, parsing, deduplication, copying, filtering/sorting, and graph preparation measurable on-device.

**Verification:** `testDebugUnitTest assembleDebug` succeeded and `git diff --check` passed. No live Firebase range cases or interactive ANR checks were run in this environment, so timing and responsiveness on the 30,000+ record database still need device confirmation. Firebase rules/schema and ESP32 files were not changed.
