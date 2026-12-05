Diagnose and fix the completely empty History List in PrawnHub V2.

Project path:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

### Confirmed observations

- Firebase Realtime Database project: `prawnhub-a5eca`
- History path: `/ShrimpHub/history`
- Firebase Console confirms that the history node contains many records.
- Dashboard live sensor readings are working.
- Firebase rules currently allow public reads under `/ShrimpHub`.
- The History List is completely empty.
- The History implementation previously used `orderByChild("timestamp").limitToLast(100)`.

### Phase 1 — Trace the complete data flow

Inspect:
- `HistoryActivity.java`
- `HistoryAdapter.java`
- History layouts
- Any History repository, model, parser, or pagination classes.

Trace the complete process:

Firebase reference → Query → DataSnapshot → Record parsing → Date filtering → Sensor filtering → Sorting → Adapter submission → RecyclerView display.

Identify exactly where records disappear.

### Phase 2 — Inspect actual data compatibility

Check whether the parser supports all existing Firebase history formats, including:

- Combined sensor records.
- Individual sensor records.
- Missing timestamp fields.
- Unix timestamps in seconds.
- Unix timestamps in milliseconds.
- String timestamps.
- Numeric and string sensor values.
- Existing historical records with different field names.

Do not assume every record has the same structure.

Check whether `orderByChild("timestamp")` excludes or incorrectly orders relevant records.

### Phase 3 — Add temporary diagnostics

Log using the tag `HistoryDebug`.

Report:
- Firebase query path.
- Query parameters.
- Snapshot existence.
- Snapshot child count.
- Number of records parsed.
- Number rejected and reasons.
- Number remaining after date filtering.
- Number remaining after sensor filtering.
- Number submitted to the adapter.
- Complete Firebase errors.

### Phase 4 — Implement the smallest safe fix

Only after establishing the root cause:

- Fix the faulty query, parser, filter, or adapter.
- Preserve all existing Firebase history records.
- Preserve Philippine timezone handling.
- Preserve date/time filters and sensor filters.
- Preserve pagination and Load Older Records.
- Ensure scrolling works.
- Avoid duplicate or missing records when loading older pages.
- Support all existing historical record formats.

### Strict restrictions

- Never delete, overwrite, migrate, or modify Firebase records.
- Do not modify Firebase database rules.
- Do not modify ESP32 firmware.
- Do not change existing Firebase paths or data formats.
- Do not remove unrelated application features.
- Do not perform destructive Git operations.
- Preserve unrelated uncommitted workspace changes.

### Phase 5 — Verify

Run the appropriate Gradle build and tests.

Report:
1. Exact root cause.
2. Files changed.
3. Before-and-after retrieval counts.
4. Whether the History List now displays records.
5. Build and test results.

If actual Firebase runtime data is required to establish the cause, do not invent results. Report the missing evidence.