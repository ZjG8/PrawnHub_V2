# Change Dashboard Pump Labels Only

Project: `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

In `app/src/main/res/layout/activity_dashboard.xml`, change only the displayed SYSTEM CONTROLS labels to this exact order:

1. Filter
2. Salt Water
3. Fresh Water
4. Drain Water

Strict requirements:
- Change only the four pump label text values.
- Preserve the existing switch IDs.
- Preserve Firebase paths and control logic.
- Preserve relay assignments and GPIO mappings.
- Preserve the Dashboard layout, styling, spacing, and all other sections.
- Do not modify any other file.
- Do not modify Arduino firmware, Growth ML, navigation, authentication, History, or Settings.

After editing, inspect `git diff` and confirm that only the four label text values changed. Run `git diff --check`.