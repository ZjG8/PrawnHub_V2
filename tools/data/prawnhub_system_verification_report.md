# PrawnHub V2 System-Wide Verification Report

**Scope:** static source/test inspection only. No Firebase project, Android device,
ESP32 board, relay, sensor, or deployed database was exercised.

## Automated evidence

- `./gradlew.bat testDebugUnitTest`: **PASS** (34 tests across 15 suites).
- The unit suite covers selected pure Java components, including DOC baseline
  limits, growth duration logic, feeder UI states, sensor forecast parsing,
  pump-key mapping, and condition evaluation. It does not test Firebase Rules,
  device UI flows, Firebase connectivity, or ESP32 hardware.

## Findings

| Module | Status | Evidence and finding |
|---|---|---|
| Authentication and role-based access | **FAIL** | `LoginActivity` verifies an administrator's `/users/{uid}` role/status, but `firebase/database.rules.json` permits every authenticated user to read and write every path. `RoleSelectionActivity` also opens the farmer dashboard without Firebase authentication, which conflicts with those rules. Client-side `SessionStore` is not an authorization boundary. |
| Admin and Farmer dashboards | **WARNING** | Dashboards, lifecycle-aware listeners, role-dependent UI, and error copy exist. A farmer cannot be confirmed to load protected Firebase data until the authentication/rules contract is fixed and tested against a deployed database. |
| Growth and experimental DOC baseline | **WARNING** | The baseline has boundary tests and is labelled experimental/reference-only. It explicitly excludes observed sample ranges, individual measurements, endpoint ML, literature references, whole-pond estimates, and harvest recommendations. It remains an unvalidated midpoint-derived baseline. |
| History and Firebase historical records | **WARNING** | `HistoryActivity` uses timestamp-indexed, bounded, paginated queries, filters, parsing, and error states. Historical record shape and pagination have not been checked with deployed data. |
| Sensor monitoring and freshness | **FAIL** | Firmware writes `/ShrimpHub/sensors_last_update`, but `DashboardActivity` does not read it or identify stale/offline sensor values. Values can therefore appear current after telemetry stops. |
| Pump, aerator, filter, and feeder controls | **FAIL** | Android maps four switches to `pump1` through `pump4`; firmware reads `pump1`, `pump2`, `filter`, and `aerator`. Thus Android `pump3`/`pump4` do not actuate the firmware filter/aerator. Feeder acknowledgement, timeout, and firmware command paths exist, but require hardware verification. |
| Firebase synchronization and error handling | **FAIL** | Multiple listeners and writes handle errors, but the deployed Rules are not role- or path-restricted. Some listener cancellation paths also only reset local state without a visible error. |
| Reports and PDF/Excel exports | **WARNING** | `ReportsActivity` loads bounded date-range history and generates PDF/XLSX share files. File creation, provider sharing, and export compatibility have not been device-tested. |
| Settings and threshold configuration | **FAIL** | Admin-only UI and input validation are present, but any authenticated user can directly write `/settings` under the current Rules. |
| ESP32 firmware and hardware integration | **FAIL** | Firmware contains placeholder Firebase account credentials and cannot be treated as configured for deployment. Pin definitions and Firebase paths exist, but sensor wiring, relay polarity, credentials, RTDB connection, and control execution are unverified. |

## Cross-system contract checks

| Contract | Result |
|---|---|
| Android/Firebase control keys | **FAIL:** Android `pump3`/`pump4` vs firmware `filter`/`aerator`. |
| Firmware/schema control keys | **FAIL:** schema declares `pump1`, `pump2`, `pump3`; firmware additionally expects `filter` and `aerator`. |
| Sensor freshness | **FAIL:** firmware produces the timestamp but Android does not consume it. |
| Feeder command path | **WARNING:** Android writes `ShrimpHub/feeder/feedNow`; firmware reads and acknowledges it, but no live-device evidence exists. |
| Growth/ML boundaries | **PASS (scope-limited):** the Android DOC baseline and Python experiment documentation describe experimental, non-actionable output and keep literature references separate. |

## Overall readiness

**Not release-ready.** The release is blocked by server-side authorization,
control-key inconsistency, missing stale-data handling, and unprovisioned/
unverified firmware.

## Critical corrections required

1. Replace the blanket authenticated rules in `firebase/database.rules.json`
   with path-specific, role-validated Rules; test admin, farmer, unauthenticated,
   and ESP32 identities against a Firebase Emulator or staging project.
2. Define one control contract in Android, schema, and firmware: `pump1`,
   `pump2`, `filter`, and `aerator` (or an explicitly approved alternative).
3. Make Android read `sensors_last_update`, define a stale threshold, visibly
   mark stale/offline telemetry, and disable unsafe commands where appropriate.
4. Provision firmware credentials securely; do not ship placeholder credentials
   or hardcode production secrets.
5. Perform integration tests with actual RTDB records, an Android device, the
   ESP32, each relay, each sensor, feeder acknowledgement/restart behavior, and
   report sharing.

## Manual demonstration checklist

- Verify admin login, inactive/non-admin rejection, farmer access, and direct
  RTDB permission denial for unauthorized paths.
- Demonstrate live sensor arrival, Wi-Fi loss, stale timestamp display, and
  recovery.
- Toggle and verify each physical pump, filter, and aerator relay.
- Trigger manual/scheduled feeding; observe accepted, feeding, completed,
  failure, timeout, and restart-recovery states.
- Verify history pagination/date filtering and PDF/XLSX export/share.
- Show DOC baseline unavailable, in-range, and out-of-range states; confirm
  harvest remains a manual decision based on actual farm conditions.
