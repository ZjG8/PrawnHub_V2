# PrawnHub V2 — Restore Compatibility With Currently Flashed ESP32

**Project:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Critical requirement

The currently flashed ESP32 firmware uses direct Firebase Boolean paths. Restore Android compatibility with that exact protocol.

### Confirmed firmware mapping

| Control | Firebase key | GPIO |
|---|---|---:|
| Filter | pump1 | 16 |
| Salt Water | pump2 | 17 |
| Fresh Water | pump3 | 27 |
| Drain Water | pump4 | 26 |

Firebase base path: `/ShrimpHub/control/`

## Required work

1. Inspect the current working-tree versions of:
   - `DashboardActivity.java`
   - `PumpControlMapper.java`
   - `ControlCommand.java`
   - `activity_dashboard.xml`
   - Firebase authorization and database rules.

2. Restore direct-path communication:
   - Write Boolean values directly to `/ShrimpHub/control/pump1` through `/pump4`.
   - Listen for state changes on those exact same paths.
   - Map controls exactly according to the confirmed table above.
   - Remove the incompatible `requests/` and `status/` protocol from these four Android pump controls.

3. Preserve the existing dashboard UI, control labels, navigation, and unrelated functionality.

4. Do not modify ESP32 GPIO assignments or firmware.

5. Do not weaken Firebase database rules or bypass authentication to make controls work. If the existing rules prevent the direct-path protocol, explain the exact authorization conflict and propose the smallest secure correction. Do not deploy rules.

6. Do not modify Growth, ML, History, feeder, reports, or other unrelated features.

7. Do not discard existing changes. Do not use `git reset`, `git clean`, or broad `git restore` commands.

## Verification

- Run relevant unit tests.
- Run `assembleDebug`.
- Check for crashes or compilation errors introduced by the control changes.
- Report the exact files changed, final control-to-path mapping, authorization limitations, and test/build results.

**Important:** Fix only the Android-to-ESP32 pump-control compatibility issue. Do not introduce a new communication protocol or redesign the application.