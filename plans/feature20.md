# CRITICAL: Fix Firebase OutOfMemoryError in PrawnHub History

Project:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

I provided Logcat evidence showing the exact cause of the History screen returning to Dashboard.

## Confirmed crash evidence

At 2026-11-20 04:33:49:

- `FATAL EXCEPTION: main`
- `Firebase Database encountered an OutOfMemoryError`
- Heap reached approximately 190–192 MB.
- Maximum heap growth limit: 201326592 bytes (192 MB).
- Stack trace includes:
  - `org.json.JSONTokener`
  - `com.google.firebase.database.util.JsonMapper.parseJson`
  - `com.google.firebase.database.connection.WebsocketConnection`
- Android force-finished `HistoryActivity`.

Earlier logs show:
- Initial Firebase read: `/ShrimpHub/history`
- `orderByChild=timestamp`
- `limitToLast=100`
- 100 children received.
- 100 records parsed into 400 sensor items.
- Subsequent range queries were issued against multiple child fields, including `timestamp`, `time`, and string-based timestamp values.

## 1. Investigate the excessive Firebase data transfer

Inspect the actual History query implementation.

Find why multiple queries are being issued against different timestamp-related fields.

Determine whether the implementation:
- Downloads the same records repeatedly.
- Queries multiple fields as fallback simultaneously.
- Creates multiple listeners for the same History data.
- Uses a broad/unbounded query alongside date-range queries.
- Starts new queries before previous queries complete.
- Keeps Firebase listeners active after their results are no longer needed.

Do not assume which one is responsible. Confirm from the code.

## 2. Use a single efficient retrieval strategy

Use the existing Firebase schema and actual record formats.

- Prefer one bounded query on the verified timestamp field.
- Use `orderByChild("timestamp")`, `startAt()` and `endAt()` where the records support numeric timestamps.
- Preserve pagination with a page size of 100.
- Use stable timestamp and Firebase push-key cursors.
- Do not query every possible timestamp field simultaneously.
- Do not download all of `/ShrimpHub/history` and filter it locally.
- Do not use an unbounded listener for History.
- Remove obsolete listeners when their requests are no longer needed.

Important: Inspect actual Firebase records before deciding which timestamp formats require fallback handling. Do not silently discard older records that use a different format.

If legacy records require a separate retrieval strategy, implement it as a bounded, sequential fallback rather than multiple simultaneous broad queries.

## 3. Control memory usage

- Avoid retaining complete Firebase snapshots after parsing.
- Parse one page at a time.
- Release temporary snapshot and parsing references when no longer needed.
- Avoid keeping duplicate raw records and expanded sensor lists unnecessarily.
- Avoid accumulating duplicate results across pages.
- Avoid building all graph datasets repeatedly during pagination.
- Do not create multiple copies of the complete History collection.
- Do not increase the heap size as the primary solution.

A background thread alone will not solve Firebase's incoming JSON parsing OutOfMemoryError. The amount of data Firebase transfers must be reduced.

## 4. Preserve all existing History functionality

Keep:
- Date/time range filtering.
- Show All History.
- All Sensors and individual sensor filters.
- Older historical records.
- Pagination.
- History List.
- Graph Analytics.
- Existing timestamp display and Asia/Manila conversion.
- All existing Firebase data.

Do not:
- Delete or rewrite Firebase records.
- Change Firebase rules or database structure.
- Change ESP32 firmware.
- Remove legacy record support.
- Change timestamp values to work around the crash.
- Simply catch and suppress OutOfMemoryError.
- Add `android:largeHeap="true"` as a substitute for fixing the query.

Preserve unrelated modifications and uncommitted workspace changes.

## 5. Verify with the exact failure scenario

Test applying a date range that previously caused the crash.

Monitor:
- Number of Firebase requests.
- Number of records transferred per request.
- Whether queries overlap.
- Memory usage before and after each page.
- Number of retained records and sensor items.
- Whether Firebase listeners are removed appropriately.

Confirm:
1. History remains open after Apply Filter.
2. Filtered records appear.
3. Pagination retrieves older records.
4. Show All History remains functional without downloading everything at once.
5. No Firebase OutOfMemoryError occurs.
6. No unexpected Dashboard navigation occurs.

Run build and tests.

Report the exact root cause in the query implementation and the evidence that the memory problem has been resolved.