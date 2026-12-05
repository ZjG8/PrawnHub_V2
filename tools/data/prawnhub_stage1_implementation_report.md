# PrawnHub Stage 1 Security Migration Report

**Date:** 2026-11-18  
**Scope:** Stage 1 only. Firebase Rules and deployed database data were not changed.

## Implemented

- Both administrator and farmer entries now open the same Firebase email/password sign-in flow. The selected role is explicit in the login intent.
- Login refreshes the Firebase ID token with `getIdToken(true)` and accepts only exact custom claims `{ role: "admin"|"farmer", enabled: true }`. Missing, disabled, unknown, malformed, or role-mismatched claims sign the user out and deny navigation.
- Protected Dashboard, Admin Dashboard, Settings, Reports, Manage Users, and Growth entry points now use refreshed custom claims rather than `SessionStore` or `/users` role/status records.
- Farmers retain Dashboard monitoring, relay requests, manual feeding, and History navigation. Admin-only entry points now cover settings/thresholds, reports, user-management screen, and culture lifecycle.
- Client-side account role/status/deletion actions in Manage Users were disabled. The screen states that a secured backend must perform provisioning.
- The relay key contract is now `pump1`, `pump2`, `filter`, `aerator`. Android no longer emits `pump3`/`pump4`; the schema uses request and device-status branches.
- Android writes relay requests to `/ShrimpHub/control/requests/{key}` and displays relay switches from `/ShrimpHub/control/status/{key}`. Firmware consumes requests and writes status after issuing the local relay command, so an Android write is not represented as an acknowledged relay state.
- Added pure JVM tests for strict claim policy and relay-key validation/mapping.

## Changed files

- Android auth/authorization: `AuthorizationClaims.java`, `FirebaseAuthorization.java`, `LoginActivity.java`, `RoleSelectionActivity.java`, `DashboardActivity.java`, `AdminDashboardActivity.java`, `SettingsActivity.java`, `ManageUsersActivity.java`, `ReportsActivity.java`, `GrowthActivity.java`.
- Control contract: `ControlCommand.java`, `PumpControlMapper.java`, `activity_dashboard.xml`, `firebase/database_schema.json`, `firmware/shrimphub_esp32/shrimphub_esp32.ino`.
- Tests: `AuthorizationClaimsTest.java`, `ControlCommandTest.java`, `PumpControlMapperTest.java`.

## Verification

Executed successfully:

```text
.\gradlew.bat testDebugUnitTest
.\gradlew.bat assembleDebug
```

The JVM suite and debug APK build both passed. `git diff --check` also passed (line-ending notices only).

## Remaining blockers and required follow-up

1. Firebase custom claims must be provisioned by a trusted Firebase Admin SDK backend, Cloud Function, or protected operator tool. This app does not and must not mint claims.
2. Current deployed RTDB Rules are intentionally unchanged and remain too broad. Stage 2 must deploy reviewed, emulator-tested path-specific Rules before server-side authorization is complete.
3. ESP32 still needs a production device-identity migration: no shared administrator account, no embedded production credentials, and preferably a gateway or hardware-backed per-device credential with short-lived tokens. The firmware change here only aligns the command paths; it does not solve provisioning.
4. Device acknowledgement currently means the firmware issued `setRelay`; it is not electrical feedback that proves a relay physically changed. Hardware feedback/safety design remains required.
5. Existing live data using flat `/ShrimpHub/control/{key}` must be migrated to `requests` and `status` branches during a coordinated staging rollout. Android, firmware, and Rules must be deployed together to avoid control interruption.

## Manual verification required

- Test enabled admin and farmer custom-claim accounts, then disabled, no-role, invalid-role, and token-refresh failure cases.
- Confirm direct navigation to every protected activity redirects unauthorized users.
- With staging RTDB and hardware, request each relay and confirm status only changes after the device processes the request; test offline, timeout, and failed-write states.
- Confirm manual feeder command acknowledgement and all admin-only settings, user-management, reports, and culture lifecycle restrictions with Firebase Emulator/staging Rules tests.

No live Firebase, emulator, device, relay, or hardware verification was claimed or performed.
