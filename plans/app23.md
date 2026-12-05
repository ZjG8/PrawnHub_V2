# CODEX TASK: Restore Original Generate Farm Reports — PrawnHub V2

## PROJECT
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## OBJECTIVE

Restore the original **Generate Farm Reports / Farm Reports** implementation exactly as it existed before the recent redesign proposal.

I do NOT want the new culture-selection-based reporting interface.

Restore the previous date-range-based reporting workflow, including:

1. Start Date
2. End Date
3. Report Preview
4. Export PDF
5. Export Excel

Preserve the original functionality, layout, and behavior wherever recoverable from the project history.

## 1. FIRST: INSPECT BEFORE CHANGING

Before editing:

- Inspect the current Git working tree using `git status`.
- Inspect recent commits using `git log`.
- Review the existing ReportsActivity.java and its XML layout.
- Check report-related helper classes and export utilities.
- Inspect available Git history, backups, and previous versions of report-related files.
- Identify which changes, if any, actually introduced the redesigned interface.

IMPORTANT: The recent redesign may have been discussed in a prompt without actually being implemented. Do not assume the source code was changed.

If the current implementation is already the original version, leave it unchanged and report that no restoration was necessary.

## 2. RESTORE THE ORIGINAL INTERFACE

Restore the original screen structure.

Expected interface:

**Farm Reports**

- Start Date
- End Date
- Report Preview
- Export PDF
- Export Excel

Keep the original visual style and layout if recoverable.

Do not introduce:

- Culture selection dropdowns.
- Culture summary cards.
- Report section checkboxes.
- A new report-preview workflow.
- Previously Generated Reports section.
- New culture-based report navigation.
- Additional report categories that were not part of the original implementation.

Do not redesign the screen.

## 3. RESTORE ORIGINAL FUNCTIONALITY

Restore the previous date-range-based reporting behavior.

### Date Selection
- Allow the Admin to select a start date.
- Allow the Admin to select an end date.
- Validate that the start date is not later than the end date.
- Preserve the original date format and date-picker behavior.

### Report Preview
- Generate the report preview using the selected date range.
- Preserve the original report content and calculations where recoverable.
- Display an appropriate message if no records are available.

### PDF Export
- Restore the original PDF export functionality.
- Preserve the previous report format, headings, tables, and output behavior.
- Ensure the generated file can be opened or shared using the existing implementation.

### Excel Export
- Restore the original Excel export functionality.
- Preserve the original workbook structure and columns.
- Ensure the exported file contains the records corresponding to the selected date range.

Do not replace the original PDF or Excel generation with a newly designed reporting system.

## 4. RESTORATION PRIORITY

Use this order:

1. Recover the original implementation from Git history, if available.
2. Recover previous report-related files from existing project backups, if available.
3. Compare current and previous implementations.
4. Restore only the original report-related changes.

Do not use:

- `git reset --hard`
- Broad `git checkout` commands that discard unrelated work.
- Repository-wide resets.
- Unnecessary dependency changes.
- Firebase database resets or migrations.

Do not overwrite unrelated uncommitted changes.

If the original implementation cannot be recovered reliably, STOP and explain what is missing. Do not invent an approximation and claim it is the original.

## 5. STRICT FILE SCOPE

Only modify files directly related to the original Farm Reports feature, such as:

- ReportsActivity.java
- Original Reports layout XML
- Original report-specific helper classes
- Original PDF and Excel export utilities

Do not modify:

- AdminDashboardActivity unless a report navigation connection is broken and restoration genuinely requires it.
- GrowthActivity
- HistoryActivity
- DashboardActivity
- LoginActivity
- RoleSelectionActivity
- SettingsActivity
- ManageUsersActivity
- ESP32 firmware
- Firebase security rules
- Existing Firebase records
- Sensor monitoring
- Feeding automation
- Notifications
- Other unrelated application screens

Do not perform unrelated refactoring.

## 6. FIREBASE AND DATA PRESERVATION

- Preserve the original Firebase paths and query behavior.
- Do not create new Firebase database paths.
- Do not change database rules.
- Do not delete, overwrite, or migrate existing records.
- Preserve the original date filtering behavior.
- Do not mix records outside the selected date range.

If the original implementation has a known Firebase loading or memory issue, identify it separately. Do not silently redesign the reporting system to address it.

## 7. TESTING

After restoration:

1. Open Farm Reports as Admin.
2. Verify Start Date selection.
3. Verify End Date selection.
4. Verify invalid date-range handling.
5. Generate Report Preview.
6. Export PDF.
7. Export Excel.
8. Verify that exported records follow the selected date range.
9. Verify that empty date ranges display an appropriate message.
10. Confirm that unrelated PrawnHub screens remain unchanged.

Run:

- `assembleDebug`
- `git diff --check`

Inspect the final Git diff and confirm that no unrelated files were modified.

## 8. FINAL RESPONSE

Report:

- Whether the original implementation was found.
- Which previous version or source was used.
- Files restored or modified.
- Whether PDF export works.
- Whether Excel export works.
- Whether date filtering works.
- Build results.
- Any remaining limitations.

## FINAL INSTRUCTION

The goal is restoration, NOT redesign.

Return Generate Farm Reports to its original date-range-based interface and behavior.

Do not introduce the recently proposed culture-based reporting system.