# PrawnHub V2 — Restore Android Controls to the Uploaded Arduino Firmware

Use the uploaded Arduino source `updated-arduino(3).txt` as the firmware reference.

Project:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Confirmed firmware control contract

The uploaded Arduino code defines:

| Control | Firebase key | GPIO |
|---|---|---:|
| Filter | pump1 | 16 |
| Salt Water | pump2 | 17 |
| Fresh Water | pump3 | 27 |
| Drain Water | pump4 | 26 |

Firebase paths:
- `/ShrimpHub/control/pump1`
- `/ShrimpHub/control/pump2`
- `/ShrimpHub/control/pump3`
- `/ShrimpHub/control/pump4`

Relay logic: active LOW.

## Objective

Restore Android's four dashboard switches to communicate with the uploaded firmware's direct Firebase control protocol.

## Required work

1. Inspect `DashboardActivity.java`, `PumpControlMapper.java`, `ControlCommand.java`, and `activity_dashboard.xml`.
2. Restore the four-control mapping exactly as documented above.
3. Make Android write Boolean values directly to `/ShrimpHub/control/pump1` through `pump4`.
4. Make Android listen to those same four paths for switch states.
5. Remove incompatible `requests` and `status` protocol usage from the pump-control flow unless a separately verified migration is necessary.
6. Preserve the existing dashboard layout, labels, navigation, and unrelated functionality.
7. Inspect Firebase rules for compatibility with this direct-control protocol. Do not weaken authentication or grant unrestricted database access.
8. Check whether the ESP32 Firebase account has the required authorization claims. Do not invent claims or credentials.
9. Do not change the GPIO assignments.
10. Do not change Growth, ML, History, feeder, reports, or other unrelated features.

## Safety

- Do not deploy Firebase rules.
- Do not flash the ESP32.
- Do not expose or reuse credentials found in source files.
- Do not delete user files or perform destructive Git operations.
- Do not modify the uploaded Arduino reference unless explicitly requested.

## Verification

Run Android unit tests and `assembleDebug`.

Report:
- Every modified file.
- Final Android-to-Firebase mapping.
- Firebase authorization compatibility.
- Test and build results.
- Any remaining blocker.

If Firebase authorization prevents safe direct control, stop and report the exact issue instead of weakening security.