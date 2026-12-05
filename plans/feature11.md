Fix the completely blank History screen in PrawnHub V2.

Project:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

### Confirmed diagnostic evidence

Firebase retrieval works successfully:

- Firebase path: `/ShrimpHub/history`
- Snapshot exists: true
- 100 records retrieved.
- 100 records parsed.
- 0 skipped records.
- 400 sensor items generated.
- Pagination successfully increases the loaded records to 796 sensor items.
- Date filtering retains all 796.
- Sensor filtering retains all 796.
- HistoryAdapter receives and submits 796 records.

Despite this, the History screen is completely blank.

### Primary task: inspect RecyclerView rendering

Inspect:
- `HistoryActivity.java`
- `HistoryAdapter.java`
- `activity_history.xml`
- Individual History item layout XML files.
- Any relevant custom views or parent layouts.

### Verify the following

1. RecyclerView is initialized using the correct view ID.
2. RecyclerView has a valid LayoutManager.
3. The correct HistoryAdapter instance is attached.
4. Adapter `getItemCount()` returns the actual submitted list size.
5. `onCreateViewHolder()` successfully inflates the correct item layout.
6. `onBindViewHolder()` binds the correct sensor name, timestamp, value, and status.
7. RecyclerView width and height are not zero.
8. RecyclerView is visible and not covered by another view.
9. Empty-state and loading views have correct visibility.
10. Parent ScrollView/NestedScrollView constraints do not prevent RecyclerView measurement or display.
11. No exception occurs during view inflation or binding.
12. The Activity instance receiving adapter updates is the currently visible instance.

### Add temporary diagnostics

Use the tag `HistoryRenderDebug`.

Log:
- RecyclerView initialization success.
- LayoutManager type.
- Adapter attachment.
- Adapter item count.
- `onCreateViewHolder()` calls.
- `onBindViewHolder()` calls.
- RecyclerView width and height after layout.
- RecyclerView visibility.
- Empty-state visibility.
- Loading overlay visibility.
- Any exceptions during item inflation or binding.

### Implement the smallest safe fix

Correct only the confirmed rendering issue.

Preserve:
- Firebase retrieval and query logic.
- Existing pagination.
- Date/time filtering.
- Sensor filtering.
- Graph analytics.
- Existing History item design.
- Bottom navigation and other screens.

Do not modify Firebase rules, Firebase records, or ESP32 firmware.

Do not remove existing features or refactor unrelated code.

### Verification

Build the project and verify that:
- History records are visibly rendered.
- Scrolling works.
- Older records load correctly.
- Date and sensor filters work.
- No duplicate records appear.

Report the exact root cause, files changed, and test/build results. Do not claim success based only on adapter item counts; verify actual RecyclerView rendering.