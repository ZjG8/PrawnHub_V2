# Restore Original PrawnHub Dashboard System Controls

Project: `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

The original SYSTEM CONTROLS labels were:

1. Filter
2. Salt Water
3. Fresh Water
4. Drain Water

These labels were changed during previous modifications. Restore the original implementation using Git history and the existing project files as evidence.

## Instructions

1. Inspect Git history and previous versions of `activity_dashboard.xml` and related dashboard control code.
2. Identify the original four control labels, order, and their corresponding Firebase keys and hardware assignments.
3. Restore the original four controls and their original ordering.
4. Restore original mappings if they were changed by previous modifications.
5. Preserve the existing ON/OFF interaction and original dashboard layout.
6. Do not invent relay assignments or assume that current GPIO mappings represent the original configuration.
7. Do not modify Growth ML, Farmer/Admin navigation, authentication, History, Settings, or unrelated files.
8. If the original mapping cannot be recovered from project history or firmware, restore only what can be verified and report unresolved assignments.

## Verification

- Confirm the displayed order is Filter, Salt Water, Fresh Water, Drain Water.
- Verify each control's Firebase key and firmware relay assignment against the original implementation.
- Run relevant tests and `git diff --check`.
- Report every modified file.

Do not redesign the dashboard or introduce new controls.