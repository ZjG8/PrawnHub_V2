# CODEX TASK: Implement User-Friendly Generate Farm Reports — PrawnHub V2

## PROJECT

`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## MAIN OBJECTIVE

Improve the existing Admin **Generate Farm Reports** feature by implementing a simple, organized, and user-friendly reporting screen.

The Admin should be able to:

1. Select a harvested prawn culture.
2. View its farming and growth summary.
3. Select report sections.
4. Preview the report.
5. Export the report as PDF or Excel.
6. Access previously generated reports.

The first historical culture to be supported is the farming cycle from October 1, 2026 to December 3, 2026.

IMPORTANT: Use actual Firebase records. These dates and measurements are examples of the existing farm cycle, not values to hardcode.

---

# 1. STRICT CHANGE SCOPE

Before editing, inspect the existing project and Git working tree.

Only modify files directly required for:

- ReportsActivity.java
- ReportsActivity layout/resources
- Reports-specific adapter or helper classes, if necessary
- PDF and Excel export utilities, if necessary

Do not modify:

- AdminDashboardActivity, except if a report navigation connection is genuinely missing. If so, report it before changing anything.
- GrowthActivity
- HistoryActivity
- DashboardActivity
- LoginActivity
- RoleSelectionActivity
- SettingsActivity
- ManageUsersActivity
- SessionStore
- ESP32 firmware
- Sensor-reading and calibration logic
- Feeding automation
- Notifications
- Existing bottom navigation behavior
- Existing Firebase authentication
- Existing sensor and feeding history behavior

Do not perform unrelated refactoring, code cleanup, or redesign.

Do not overwrite uncommitted changes.

If implementation requires modifying a prohibited file, STOP and explain why before proceeding.

# 2. USER-FRIENDLY REPORTS SCREEN

Screen title:

**Generate Farm Reports**

Subtitle:

"View, review, and export your farm production records."

Use simple labels, readable text, clear spacing, and a vertically scrollable layout.

Avoid excessive statistics, technical terminology, and unnecessary cards.

Recommended screen order:

1. Select Culture
2. Culture Summary
3. Report Contents
4. Preview Report
5. Export PDF / Excel
6. Previously Generated Reports

# 3. SELECT CULTURE

Display available harvested cultures from the existing:

`/growth/cultures/{cultureId}`

Show each culture with:

- Culture number or confirmed culture ID.
- Start date.
- Harvest/completion date.
- Status.
- Latest measured weight range, if available.

Sort by harvest date, newest first.

Allow the Admin to select a culture.

When a culture is selected, all summary data and exports must use only that culture's associated records.

Do not mix measurements or logs from different cultures.

If there are no harvested cultures, display:

"No harvested cultures yet."

"Completed culture records will appear here after harvesting."

Do not hardcode Culture #1 or the October–December dates.

# 4. CULTURE SUMMARY

After selection, show a compact summary.

Include:

- Culture ID.
- Start date.
- Harvest/completion date.
- Culture duration in DOC.
- Initial measured weight range.
- Latest measured weight range.
- Latest measurement date and DOC.
- Culture status.

Use readable date formats.

For missing data, display "Unavailable."

Do not treat measured sample ranges as pond-wide averages.

For the existing October 1–December 3, 2026 culture, use the actual saved records if verified:

- Start date: October 1, 2026.
- Harvest date: December 3, 2026.
- Latest recorded measurement: DOC 63.
- Latest measured individual prawn sample range: 12–15 g.
- Initial measured sample range: 0.7–1 mg.

Never hardcode these values.

# 5. REPORT CONTENTS

Allow Admin to choose which report sections to include.

Default selections:

- Culture Production Summary
- Growth Development
- Water Quality
- Feeding Activity
- Harvest Information

Use simple checkboxes with short descriptions.

Example:

Culture Production Summary
"Basic information about the selected farming cycle."

Growth Development
"Recorded prawn weight measurements and growth chart."

Water Quality
"Temperature, salinity, turbidity, and water-level records."

Feeding Activity
"Recorded manual and automatic feeding events."

Harvest Information
"Recorded harvest dates, types, and quantities."

Allow partial selection.

If a section has no associated records, clearly indicate that its data is unavailable or incomplete. Do not invent records to fill the report.

# 6. REPORT PREVIEW

Add a button:

**Preview Report**

The preview should show the actual report content before export.

Organize the preview into:

## A. Culture Information
- Culture ID
- Start date
- Harvest date
- Duration
- Status

## B. Growth Development
- Initial measured weight range.
- Latest measured weight range.
- Measurement date and DOC.
- Low/high measured-range chart.
- Measurement table containing DOC, date, low endpoint, high endpoint, and sample count when available.

## C. Water Quality
When reliable data exists, show:
- Temperature min/max/average.
- Salinity min/max/average.
- Turbidity min/max/average.
- Water-level min/max/average.
- Relevant trend charts.
- Missing-data periods.

Use valid sensor records within the selected culture period.

## D. Feeding Activity
When records exist, show:
- Feeding event count.
- Feeding date and time.
- Manual or automatic feeding classification.
- Actual recorded feed quantity, if available.

Do not calculate actual feed consumption from a planned schedule.

## E. Harvest Information
Show:
- Harvest date.
- Partial or final harvest classification, if recorded.
- Harvested quantity, if recorded.
- Harvest weight, if recorded.
- Notes, if recorded.

Show "Unavailable" when information was not recorded.

IMPORTANT:

The 12–15 g measurement is an individual prawn sample range. It is not total harvest biomass, total yield, or pond-wide average weight.

Do not invent:
- Total harvested kilograms.
- Number of harvested prawns.
- Survival rate.
- Production efficiency.
- Average weight without appropriate individual measurements.

# 7. PDF EXPORT

Add a clear button:

**Export PDF**

Generate a professional, printable farm report.

PDF structure:

1. PrawnHub report title and generation date.
2. Culture Information.
3. Culture Production Summary.
4. Growth Development chart and measurement table.
5. Water Quality summary and charts, if selected.
6. Feeding Activity, if selected.
7. Harvest Information, if selected.

Requirements:

- Clear headings.
- Consistent formatting.
- Readable tables.
- Correct units.
- Page numbers when appropriate.
- No clipped tables or charts.
- Include a note distinguishing measured sample ranges from averages or total biomass.

Save the PDF using a meaningful filename, for example:

`PrawnHub_Culture1_FarmReport_2026-12-03.pdf`

Do not overwrite previously generated reports without confirmation.

# 8. EXCEL EXPORT

Add a clear button:

**Export Excel**

Generate a structured `.xlsx` workbook.

Suggested worksheets:

1. Culture Summary
2. Growth Measurements
3. Water Quality
4. Feeding Records
5. Harvest Records

Only include worksheets for selected sections, plus the mandatory Culture Summary.

Requirements:

- Clear column headings.
- Correct dates and units.
- Numeric cells for numeric measurements.
- Separate low and high weight endpoints.
- Preserve original recorded values.
- Use actual Firebase records.
- No invented values.
- Missing data must be represented clearly.

Use the existing project-compatible Excel generation approach. Do not introduce unnecessary dependencies.

# 9. PREVIOUSLY GENERATED REPORTS

Add a simple section:

**Previously Generated Reports**

Display:
- Report filename.
- Culture ID.
- Generation date.
- File format (PDF or Excel).
- Open/share action, if supported by the existing implementation.

Store generated files locally or use an existing appropriate storage mechanism.

Do not upload reports to Firebase or create new database paths without explicit approval.

Do not claim that a report is saved until file creation succeeds.

# 10. USER EXPERIENCE

The Admin workflow should be:

Select Culture
    ↓
Review Culture Summary
    ↓
Choose Report Contents
    ↓
Preview Report
    ↓
Export PDF or Excel
    ↓
Open or Share Generated Report

Use simple button labels:

- Select Culture
- Preview Report
- Export PDF
- Export Excel
- View Report

Show clear loading, success, empty, and error states.

Prevent duplicate export operations while an export is processing.

Do not display technical Firebase error details directly to ordinary users. Show a readable message while retaining useful diagnostic information for development.

# 11. DATA INTEGRITY

- Read from existing Firebase records.
- Do not modify or delete existing culture data.
- Do not create duplicate culture records.
- Do not change database rules.
- Do not reset or migrate Firebase data.
- Use culture IDs to associate measurements.
- Include only records that can be reliably associated with the selected culture.
- Do not assign older records with unconfirmed culture IDs.
- Respect actual timestamps and Asia/Manila date formatting.
- Do not use predictions as measured values.

If sensor or feeding records cannot be reliably associated with a culture, explain the limitation in the report rather than presenting them as verified culture-specific records.

# 12. TESTING

Test the following:

1. No harvested cultures.
2. One harvested culture.
3. Multiple harvested cultures.
4. Switching between cultures.
5. Missing initial or latest measurements.
6. Missing sample count.
7. Missing harvest quantity.
8. Empty water-quality records.
9. Empty feeding records.
10. PDF generation.
11. Excel generation.
12. Previously generated report listing.
13. Large measurement tables and multiple PDF pages.
14. Existing Admin navigation and unrelated app screens remain unchanged.

Run:

- `assembleDebug`
- `git diff --check`

Inspect the complete Git diff.

# 13. FINAL REPORT

Report:

- Files modified.
- New UI components.
- Firebase paths read.
- PDF and Excel export implementation.
- How culture-specific data is filtered.
- How unavailable data is handled.
- Build and test results.
- Any missing data or limitations.

## FINAL STRICT RULE

Only implement Generate Farm Reports and its directly necessary supporting files.

Do not modify other PrawnHub screens, workflows, authentication, navigation, ESP32 firmware, Firebase data, or Firebase security rules.

If a requested feature cannot be implemented within this scope, STOP and explain the dependency instead of modifying unrelated components.