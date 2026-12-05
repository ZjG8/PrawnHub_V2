# PrawnHub V2 — Recover Original Four-Pump Controls

**Project:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Objective

Recover the original working four-pump control communication between the Android application, Firebase Realtime Database, and ESP32.

The original dashboard controls must remain:

1. Filter
2. Salt Water
3. Fresh Water
4. Drain Water

Their documented Firebase mapping is:

- Filter → `pump1`
- Salt Water → `pump2`
- Fresh Water → `pump3`
- Drain Water → `pump4`

## Required investigation

Before editing:

1. Inspect the existing project and the supplied historical documentation.
2. Inspect Git history for the original Android control implementation.
3. Inspect the current ESP32 firmware and determine the actual relay GPIO assignments from documented wiring and historical code.
4. Inspect Firebase rules and identify authorization conflicts.
5. Determine why the Machine48 changes broke the existing controls and whether they introduced application startup or navigation regressions.
6. Do not assume the current firmware's `filter` and `aerator` keys represent the original four pumps.

## Required repairs

- Restore consistent Firebase command paths between Android and ESP32.
- Restore the original four-control mapping.
- Ensure Android reads the correct actual relay state.
- Ensure ESP32 processes all four control commands.
- Preserve active-low relay behavior if confirmed by the actual hardware implementation.
- Ensure Firebase rules permit only properly authorized users and the intended device operations.
- Do not weaken database security by enabling unrestricted reads or writes.
- Do not invent GPIO assignments.
- Preserve the existing physical wiring.

## Strict preservation requirements

Do not redesign or replace the Android application.

Do not modify:
- Dashboard visual layout or labels.
- Bottom navigation.
- Welcome and role selection screens.
- Admin login and authentication flow unless required to fix a demonstrated crash.
- Growth implementation or ML assets.
- History implementation.
- Settings implementation.
- Feeder functionality.
- Existing reports or other working features.

Do not delete files, plans, ML assets, datasets, tests, or research artifacts.

Do not run destructive Git commands such as `git reset`, `git clean`, or broad `git restore`.

## Validation

After the minimal necessary changes:

1. Build the Android debug APK.
2. Run relevant unit tests.
3. Check that all four switch mappings are correct.
4. Check that Firebase request and status paths match between Android, ESP32, and database rules.
5. Verify that the ESP32 firmware compiles if the required toolchain is available.
6. Report every changed file and explain why it changed.
7. Report any remaining hardware or Firebase deployment steps.

If the original GPIO mapping or device authorization cannot be established from project evidence, STOP and report the missing information instead of guessing.

**Priority: Restore the original four-pump controls while preserving the existing PrawnHub V2 application.**