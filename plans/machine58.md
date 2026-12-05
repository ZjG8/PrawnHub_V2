# Safe Recovery — PrawnHub Control System

**Project:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Priority

Restore the existing Android-to-Firebase-to-ESP32 pump control functionality. The control system stopped working after recent Android changes.

## Strict safety rules

1. Inspect the current Git status and complete diffs before editing.
2. Create a backup of every file that will be modified, preserving its current contents.
3. Do not run `git reset`, `git clean`, `git restore .`, or discard unrelated changes.
4. Do not modify ESP32 firmware.
5. Do not redesign the Dashboard or change unrelated screens, navigation, authentication, roles, History, or Settings.
6. Do not introduce a new Firebase control architecture.
7. Preserve existing user work and report every modified file.

## Verified ESP32 control contract

The supplied firmware reads these Firebase paths:

- `/ShrimpHub/control/pump1` → GPIO16
- `/ShrimpHub/control/pump2` → GPIO17
- `/ShrimpHub/control/pump3` → GPIO27
- `/ShrimpHub/control/pump4` → GPIO26

The firmware uses active-low relays: `true` activates the relay and `false` deactivates it.

The firmware reads these four pump keys directly. It does not read `control/requests` or `control/status`.

## Intended Dashboard controls

Preserve the original control names and order:

1. Filter → pump1
2. Salt Water → pump2
3. Fresh Water → pump3
4. Drain Water → pump4

These labels must use the corresponding `pump1` through `pump4` Firebase keys, not separate `filter` or `aerator` keys.

## Required work

1. Inspect `DashboardActivity.java`, `activity_dashboard.xml`, and any related Firebase control listeners.
2. Identify all changes that caused the Android app to write to `control/requests` or read from `control/status`.
3. Restore direct Firebase writes and listeners using `/ShrimpHub/control/pump1` through `/ShrimpHub/control/pump4`.
4. Ensure each switch reads its current state from the same Firebase path it writes to.
5. Preserve existing Firebase connection handling, authentication rules, Dashboard layout, and unrelated features.
6. Check whether any other Android code writes to or listens for the old incompatible control paths. Do not change unrelated code.
7. Verify the four controls are independently addressable and that their true/false states are handled consistently with the ESP32 active-low relay behavior.

## Verification

- Run `git diff --check`.
- Run relevant Android unit tests.
- Run `.\gradlew.bat assembleDebug`.
- Inspect the final diff and confirm no unrelated files were changed.
- Do not claim physical relay operation is verified unless actual hardware testing has been performed.

## Final report

Provide:
- Root cause identified.
- Files modified and why.
- Exact Firebase paths used by each switch.
- Build and test results.
- Any remaining hardware or Firebase configuration checks.

Do not proceed with Growth ML changes during this recovery task.