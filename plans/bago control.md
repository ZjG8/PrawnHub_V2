Update only the SYSTEM CONTROLS labels in the existing PrawnHub Farmer Dashboard.

Project: `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

Replace the existing pump labels and display them in this exact order:

1. Pump 1 — Filter
2. Pump 2 — Salt Water
3. Pump 3 — Fresh Water
4. Pump 4 — Drain Water

Requirements:
- Keep the existing SYSTEM CONTROLS section.
- Preserve the current layout, styling, spacing, and ON/OFF controls.
- Preserve the existing Firebase paths, relay assignments, GPIO mappings, and pump control behavior.
- Do not change any other dashboard section.
- Do not modify Farmer/Admin navigation, authentication, History, Growth, Settings, or ML files.
- Do not change the underlying pump-to-control mapping just to change displayed labels.
- Inspect the existing mappings first. If they do not match the requested labels, report the discrepancy instead of silently changing hardware behavior.

After the change, verify the displayed order and run `git diff --check`.

Report the exact file changed and confirm that no unrelated files were modified.