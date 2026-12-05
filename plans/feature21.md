# Fix PrawnHub V2 History Date-Range Loading and RecyclerView Performance

Act as a senior Android developer specializing in Java, Firebase Realtime Database, RecyclerView, and performance optimization.

## Problem

The History screen in PrawnHub V2 gets stuck loading when the user applies a date and time range. Firebase retrieves the records, but the history list does not appear until the entire range finishes loading.

Current Logcat evidence:
- Approximately 49,686 unique Firebase records retrieved.
- Approximately 198,744 sensor list items generated.
- Range loading takes approximately 60.7 seconds.
- The app remains on the History page with the loading message instead of displaying records progressively.

### Identified code issue

In `HistoryActivity.java`, the `render()` method contains:

```java
if (!alive() || (loading && range) || (loading && noLoadedRows)) return;
```

This prevents the History list from rendering while a date-range query is still loading.

Additionally, `mergeRange()` only calls `render()` after `finishRangeIfDone()` indicates that loading has finished:

```java
finishRangeIfDone(request);
if (!loading) render();
pumpRangeReads(request);
```

However, do not simply remove these conditions. Doing so could cause repeated submissions of extremely large lists to `ListAdapter` and `DiffUtil`.

## Main objective

Implement progressive, memory-efficient History loading so that records appear as soon as the first Firebase page is retrieved, while subsequent pages continue loading in the background.

The user must still be able to access every record within the selected date range, including older records.

## Required implementation

### 1. Progressive date-range loading

- Display the first successfully retrieved batch immediately.
- Continue retrieving subsequent Firebase pages in the background.
- Update the visible History list as additional batches arrive.
- Do not wait for all range streams and pages to finish before displaying the first records.
- Show a loading indicator while more records are being retrieved.
- Remove the loading indicator only when retrieval is complete or fails.
- Do not block the Android main thread with Firebase parsing, sorting, filtering, or large list operations.

### 2. Bounded RecyclerView updates

The current implementation generates four `HistoryItem` objects for every combined sensor record.

Do not submit approximately 198,744 items to `ListAdapter` in one operation.

Implement bounded display pagination:
- Keep the complete retrieved dataset in the background data collection.
- Submit only a manageable batch of visible rows to `HistoryAdapter`.
- Add a Load More button or reliable scroll-based pagination.
- Append the next batch when requested.
- Prevent duplicate rows when appending.
- Avoid repeatedly sorting and submitting the entire dataset after every Firebase page.
- Use appropriate background processing and main-thread UI updates.
- Preserve stable item IDs and correct `DiffUtil` behavior.

The display limit must never become a permanent retrieval limit. The user must be able to access all records matching the selected date/time range.

### 3. Exact date and time filtering

Preserve the existing:
- Start Date and Time picker.
- End Date and Time picker.
- Apply Filter button.
- Show All History button.
- Asia/Manila timezone handling.
- Exact timestamp filtering.
- Numeric timestamp fallback where applicable.
- Existing timestamp parsing and conversion behavior unless a verified bug requires a correction.

Do not replace exact time filtering with date-only filtering.

### 4. Sensor filtering

Preserve all existing sensor options:
- All Sensors
- Temperature
- Salinity
- Turbidity
- Water Level

Changing the sensor filter must update the displayed rows correctly without restarting Firebase retrieval unnecessarily.

Ensure that Load More works with the selected sensor filter.

### 5. Charts

Preserve all four existing charts:
- Temperature
- Salinity
- Turbidity
- Water Level

Keep the existing chart point limit of 500 or another appropriate bounded limit.

Charts must continue updating as additional records arrive without causing repeated expensive processing.

### 6. Firebase pagination and data integrity

Preserve:
- Firebase path: `/ShrimpHub/history`
- Existing Firebase database schema.
- Existing Firebase security rules.
- Existing Firebase authentication behavior.
- Existing Firebase record keys.
- Existing pagination cursor behavior where correct.
- Existing duplicate prevention.
- Existing support for combined sensor records and legacy one-sensor records.

Do not:
- Delete Firebase records.
- Rewrite or migrate Firebase data.
- Change Firebase paths.
- Change database rules.
- Change ESP32 firmware.
- Replace the current Firebase architecture.
- Introduce simulated records or sample data.

### 7. Loading, empty, and error states

Implement clear states for:
- Initial loading.
- First records displayed while more records load.
- Loading additional display rows.
- Completed retrieval.
- No records found.
- Firebase retrieval failure.
- Partial retrieval failure.

The list must remain visible when additional pages are still loading.

### 8. Lifecycle and concurrency

Ensure:
- Old requests cannot update a newly selected date range.
- Generation/request checks remain correct.
- Background tasks cannot update a destroyed Activity.
- Firebase listeners are properly removed when requests are cancelled.
- Multiple Load More clicks cannot append the same rows.
- Repeated filter applications do not mix results from different ranges.
- The app remains responsive while retrieving large ranges.

## Files to inspect

Inspect the complete implementation before modifying anything, especially:

- `HistoryActivity.java`
- `HistoryAdapter.java`
- `HistoryItem.java`
- `HistoryRangeQuery.java`
- `HistoryTime.java`
- `activity_history.xml`
- The History RecyclerView item layout.

Check how `adapter.submitList()` currently works, how range cursors advance, how records are deduplicated, and how the loading and empty-state TextViews are updated.

You may introduce a small helper class if it materially improves the implementation, but avoid unnecessary architectural changes.

## Acceptance criteria

The implementation is successful only if:

1. Applying a date/time range displays the first available records without waiting for the entire range to finish.
2. Additional records continue loading without freezing the screen.
3. The user can progressively access all records in the selected range.
4. Load More does not create duplicate rows.
5. Changing the sensor filter displays the correct records.
6. Exact start and end time boundaries are respected.
7. Charts remain functional.
8. Show All History continues working.
9. Large date ranges do not submit the entire dataset to RecyclerView at once.
10. No Firebase records, rules, schema, or ESP32 firmware are modified.
11. Existing navigation and unrelated screens remain unchanged.

## Testing and final report

After implementation:

- Build the Android debug APK.
- Run available unit tests.
- Check for compilation errors.
- Inspect the final Firebase pagination and cursor behavior.
- Verify that the first batch becomes visible before the remaining pages finish.
- Verify that Load More retrieves additional rows.
- Verify that changing filters does not mix old and new results.

Report:
1. Root cause.
2. Files modified.
3. How progressive retrieval and display pagination work.
4. How access to all historical records is preserved.
5. Build and test results.
6. Any remaining limitations.

**Important:** Preserve existing unrelated and uncommitted changes. Do not perform destructive Git operations or revert unrelated work. Do not claim that the fix works unless it has been tested.