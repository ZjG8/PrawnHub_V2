# Codex Task: Simplify Growth History Display

## Objective
Remove the verbose diagnostic and technical text currently displayed inside the Growth History section of PrawnHub Growth Activity.

The current display includes event counts, culture ID diagnostics, legacy chronology information, farm-entered record counts, lengthy measurement explanations, and a repeated latest-weight description.

Remove this verbose content from the user-facing UI.

## Keep these Growth History elements
- Growth History heading.
- Measurement coverage, presented in a short farmer-friendly format.
- Latest observed measurement.
- Low/high measured-range chart, when verified data exists.
- Optional compact measurement records, if the existing design already supports them.

## Remove these elements from the visible UI
- "10 measured sample-range events across DOC 0-63"
- Legacy chronology and unconfirmed culture ID details.
- Independent culture ID counts.
- Farm-entered record counts.
- Repeated "LATEST MEASURED WEIGHT - Verified measured record" block.
- Long explanations about sample ranges, means, confidence intervals, individual records, and pond biomass.
- The verbose DOC-by-DOC text list currently displayed below the chart.

Do not delete the underlying Firebase records or measurement data.

## Latest Weight section
Keep Latest Weight as its own section. Do not duplicate its weight, date, or DOC information inside Growth History unnecessarily.

## Data integrity
- Preserve all existing measurements.
- Do not modify Firebase data or database rules.
- Do not change measurement calculations, chart data, culture associations, or ML predictions.
- Do not convert sample ranges into averages.
- Keep the existing verified-data filtering.

## Scope restrictions
- Modify only Growth Activity UI-related files.
- Do not modify Dashboard, History, Settings, Login, navigation, ESP32 firmware, or other application features.
- Preserve active, harvested, and new-culture behavior.

## Verification
- Run `assembleDebug`.
- Run `git diff --check`.
- Confirm that Growth History no longer displays the verbose diagnostic block.
- Confirm that the chart and latest measured data still work.

Report all modified files and summarize the exact UI elements removed.