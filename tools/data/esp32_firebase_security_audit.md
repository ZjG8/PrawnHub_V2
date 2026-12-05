# ESP32 / Firebase Security Compatibility Audit

Audit date: 2026-11-16  
Scope: read-only inspection of the repository firmware and comparison with `tools/data/firebase_auth_security_implementation_plan.md`. No firmware, Android code, Firebase data, rules, credentials, or cloud configuration was changed.

## Evidence labels

**Confirmed** means directly observed in the checked-in firmware. **Recommendation** is a future design option. **Unknown** must be confirmed by the owner or live Firebase/device inspection.

## 1. Firmware located and confirmed authentication method

### Confirmed

The farm firmware source is present at `firmware/shrimphub_esp32/shrimphub_esp32.ino`. It uses `Firebase_ESP_Client` with `FirebaseAuth` and `FirebaseConfig`.

`connectToFirebase()` sets an API key and RTDB URL, assigns `auth.user.email` and `auth.user.password` from compile-time macros, then calls `Firebase.begin(&config, &auth)`. This is Firebase Authentication email/password sign-in from the ESP32; it is not Firebase Admin SDK, a custom token, service-account authentication, anonymous authentication, or an unauthenticated database client.

The checked source contains placeholder Wi-Fi and Firebase email/password macro values. It also contains the Firebase project API key and database URL. Firebase Web API keys and RTDB URLs identify a project and are not, by themselves, privileged secrets; however, any real device email/password embedded during deployment is extractable from the firmware image/source and must be treated as a credential requiring rotation and revocation.

The source does not set or inspect Firebase custom claims. It uses one `FirebaseData` instance and standard RTDB get/set/remove calls. Therefore the firmware can receive claims only if the signed-in Firebase Auth account is assigned them by trusted Admin SDK infrastructure; it cannot self-assign claims.

The firmware configures Arduino OTA but does not configure an OTA password or signed-firmware verification in the inspected file. This is a separate local-network/device security concern.

## 2. Confirmed operation timing and data behavior

| Operation | Confirmed cadence/trigger | Behavior |
|---|---|---|
| Sensor reading | Every 3 seconds | Reads temperature, TDS, turbidity, and water level into memory. |
| Firebase sensor publish | Every 15 seconds when Wi-Fi is connected | Writes live values, alerts, legacy history rows, and one grouped history row. |
| Settings/control refresh | After each 15-second sensor publish; once during setup | Reads settings, feeder configuration, and four relay-control values. |
| Feeder-command poll | Every 1 second | Reads feeder command/configuration paths and legacy feed triggers. |
| Schedule check | Every 1 second | Uses RTC and persisted schedule occurrence to avoid repeating a minute after restart. |
| Startup | After Wi-Fi/Firebase connection | Reads history counter, initializes feeder/schedule defaults when values are absent, then reads settings. |

Time comes from a DS3231 RTC when available. `getTimestamp()` produces `YYYY-MM-DD HH:mm:ss`; `getUnixTime()` produces RTC Unix seconds. If the RTC is unavailable, the firmware emits `boot-{millis}` timestamps and uses uptime seconds, which are not wall-clock timestamps and can collide after restart.

The firmware does individual RTDB operations; no `updateNode`/atomic multi-path write is present. A partially failed publish can therefore leave related values out of sync.

## 3. Complete confirmed RTDB inventory

### Reads

| Path | Value/type expected | Purpose |
|---|---|---|
| `/history_meta/next_id` | integer | Restores legacy-history sequence at startup. |
| `/settings/max_temp`, `/min_temp`, `/max_turb`, `/overflow_limit`, `/min_oxygen`, `/min_ph`, `/max_ph` | float | Sensor/alert thresholds. |
| `/settings/min_sal`, `/max_sal`, `/feed_interval_hours` | integer | Salinity thresholds and schedule interval. |
| `/settings/feed_time` | string | Read into firmware configuration. |
| `/ShrimpHub/feeder/feedAmount`, `/feedCount` | integer | Current feeder amount/count. |
| `/ShrimpHub/feeder/autoFeedEnabled`, `/feeding`, `/feedNow` | boolean | Automation state, cancellation state, and manual feed command. |
| `/ShrimpHub/feeder/feedHour1..3`, `/feedMinute1..3` | integer | Preferred feed schedule. |
| `/ShrimpHub/schedule/feedHour1..3`, `/feedMinute1..3` | integer | Legacy fallback schedule. |
| `/ShrimpHub/feeder/lastScheduledOccurrence` | string | Restart-safe scheduled-feed deduplication. |
| `/ShrimpHub/control/pump1`, `/pump2`, `/filter`, `/aerator` | boolean | Relay commands. |
| `/ShrimpHub/control/feed`, `/motor_trig` | boolean | Legacy manual-feeder triggers. |

### Writes and deletes

| Path | Payload/operation | Trigger |
|---|---|---|
| `/aquarium/temp_val`, `/tds_val`, `/turb_val`, `/water_lvl`, `/oxygen_val`, `/do_val`, `/ph_val` | float sensor values | Each 15-second publish |
| `/aquarium/last_sync` | timestamp string | Each 15-second publish |
| `/ShrimpHub/temperature`, `/tds`, `/turbidity`, `/waterLevel` | float sensor values | Each 15-second publish |
| `/ShrimpHub/sensors_active` | `true` boolean | Each 15-second publish |
| `/ShrimpHub/sensors_last_update` | Unix-seconds string | Each 15-second publish |
| `/history/log_{sequence}` | JSON: `param_type`, `timestamp`, `rec_val`, `status` | Four legacy sensor rows per publish; one `feed` row after successful feed |
| `/history_meta/next_id` | incremented integer | After each legacy history row |
| `/history/log_{sequence-100}` | remove/delete | After legacy sequence exceeds 100 |
| `/ShrimpHub/history/{unixSeconds}` | JSON: `timestamp` as string, `temperature`, `tds`, `turbidity`, `waterLevel` | One grouped row per 15-second publish |
| `/ShrimpHub/feeder/feeding` | boolean | Startup, feeder start/stop/cancel |
| `/ShrimpHub/feeder/commandStatus` | `accepted`, `feeding`, `completed`, or `failed` string | Manual feeder command lifecycle |
| `/ShrimpHub/feeder/lastCommandTime` | Unix-seconds integer | Command-status write |
| `/ShrimpHub/feeder/feedNow` | `false` boolean | Feed completion/cancellation acknowledgment |
| `/ShrimpHub/feeder/feedCount` | incremented integer | Completed feed |
| `/ShrimpHub/feeder/lastFeedTime` | readable timestamp string | Completed feed |
| `/ShrimpHub/feedLogs/log_{unixSeconds}_{millis}` | JSON: `timestamp`, `date`, `feedAmount`, `type` | Completed feed |
| `/ShrimpHub/feeder/lastScheduledOccurrence` | schedule key string | New scheduled-feed occurrence |
| `/ShrimpHub/feeder/nextScheduleRule` | descriptive schedule string | New scheduled-feed occurrence |
| `/ShrimpHub/control/feed`, `/motor_trig` | `false` boolean | Acknowledges legacy manual feed trigger |
| `/ShrimpHub/control/filter`, `/pump1` | boolean | Ammonia/overflow automatic action |
| `/alerts/ammonia_risk`, `/overflow_risk`, `/temp_alert`, `/sal_alert`, `/turbidity_alert`, `/oxygen_alert`, `/ph_alert` | boolean | Every relevant alert evaluation/15-second cycle |
| `/ShrimpHub/feeder/feedAmount`, `/feedCount`, `/autoFeedEnabled` | default values only when reads fail at startup | Initialization |
| `/ShrimpHub/feeder/feedHour1..3`, `/feedMinute1..3` | default values only when reads fail at startup | Initialization |

### Confirmed payload observations

* Four legacy rows are written for every sensor publish, using a root-level `/history` path. This is separate from `/ShrimpHub/history`, which Android currently reads.
* Grouped history uses a Unix-second key. At a normal 15-second interval this should be unique, but RTC loss/reset or multiple writers can overwrite a key.
* The device deletes legacy `/history` records after 100 sequence numbers; it never deletes `/ShrimpHub/history` records.
* `feedAmount` in `/ShrimpHub/feedLogs` is the number of motor steps (`stepsCount`), even though the Android UI labels feeder amount in grams. This is a confirmed semantic mismatch requiring resolution before schema validation.
* The device controls relays based on RTDB values and can itself overwrite `/ShrimpHub/control/filter` and `/pump1` during alert logic. Command ownership is therefore shared today.

## 4. Device security weaknesses

### Confirmed

1. The firmware authenticates as a regular Firebase email/password user. Under the current checked-in rules (`auth != null` root read/write), that identity can read or mutate the entire RTDB, including `/users`, `/growth`, `/settings`, and any future farm-weight observations.
2. Any actual email/password compiled into the ESP32 can be extracted by someone with firmware/source access; a single shared device account would allow impersonation of any device using it.
3. Device operations span broad root paths: `/aquarium`, `/history`, `/history_meta`, `/alerts`, `/settings`, and `/ShrimpHub`. A least-privilege policy must explicitly include all of them or firmware will fail.
4. The device performs control writes (`/ShrimpHub/control/filter`, `/pump1`) and initializes schedule/feeder configuration values. The proposed user policy cannot make `/ShrimpHub/control` or `/feeder` simply admin-write/device-read without breaking these writes.
5. Legacy trigger acknowledgement and `feedNow` clearing mean both a user and the device write some of the same command leaves. Race conditions and unclear actor provenance are possible.
6. Individual sequential RTDB writes mean no atomic integrity boundary exists for a telemetry batch or feed completion.
7. RTC failure produces uptime-derived timestamps, reducing traceability and making time-based rules/data validation unsafe.
8. Unauthenticated/passwordless OTA settings in the inspected source create a local-network firmware-modification risk.

### Unknown

* Whether placeholders are replaced in the deployed image, whether the device account is unique per device, and whether that account is shared with an Android administrator.
* The claims, enabled/disabled status, MFA policy, password rotation, and password-reset exposure of the actual device account.
* Whether deployed rules differ from `firebase/database.rules.json`.
* Whether the device uses TLS certificate validation successfully in its installed library/build, how secrets are flashed/stored, and whether flash encryption/secure boot are enabled.
* The number of deployed devices and whether they require separate authorization/revocation.

## 5. Compatibility with the custom-claims user architecture

The previous plan correctly identified device identity as blocking. This audit resolves one part of that unknown: the firmware uses Firebase Auth email/password and can be assigned a custom claim by a trusted Admin SDK, but it currently has no separate restricted identity design in source.

### Requirements

1. Do not give the device `admin` or `farmer` claims. Assign a distinct role such as `device` plus `enabled=true`, ideally with a device identifier claim and one Firebase Auth account per physical device.
2. RTDB rules must deny by default and grant the device account only the exact read/write leaves in the inventory above. Farm-weight observations, `/growth`, `/users`, user preferences, and unneeded settings must remain inaccessible to the device.
3. Preserve the existing device-read requirements for settings, feeder schedule/configuration, control values, and legacy paths until firmware is migrated. Denying any required read causes control/schedule behavior to degrade.
4. Preserve device writes for live telemetry, both history formats, alerts, feeder status/logs, command acknowledgements, and automatic relay actions until a reviewed firmware/schema migration removes them.
5. Admin/farmer rules must be disjoint from device writes. A farmer must never acquire device write access by changing a client-side role record.
6. Test claims/rules against a staging device or faithful integration harness before changing production rules. Emulator rules tests alone cannot verify the ESP32 Firebase library's token refresh, connectivity, and error handling.

## 6. Recommended secure device-authentication options

| Option | Benefits | Trade-offs / suitability |
|---|---|---|
| Dedicated Firebase Auth email/password account per ESP32, assigned a `device` custom claim | Smallest change to this firmware/library; rules can restrict exact paths; account can be disabled or password rotated | Password remains a recoverable embedded credential; no strong hardware attestation; requires secure provisioning and one account per device. Suitable as a transitional design. |
| Device-to-backend gateway with mutual TLS or signed device credentials; backend uses Admin SDK | No direct RTDB credential/permission in device; server can validate payloads, audit, rate-limit, issue commands, and enforce per-device tenancy | Requires a backend, certificate provisioning/rotation, monitoring, and firmware protocol change. Stronger long-term design. |
| Short-lived custom-token exchange from a dedicated provisioning backend | Can issue narrowly scoped/rotatable device sessions without shipping a user password | ESP32 still needs a secure bootstrap credential and backend; Firebase custom tokens are minted only by Admin SDK. Do not embed a service account or token-minting key. |
| Firebase App Check/custom attestation in addition to Auth | May reduce abuse from non-genuine clients when supported by the chosen device/token architecture | Not a replacement for Authentication or RTDB authorization; ESP32 does not gain secure hardware attestation merely by using App Check. Validate current platform/library support before selecting it. |

**Recommendation:** use a unique `device` Auth account plus strict claims/rules only as a controlled short-term transition, with flash encryption/secure boot and an operator password-rotation procedure. Prefer a gateway architecture for production equipment that can feed pumps and dispense feed.

## 7. Exact changes eventually required

These are future changes only; none were made by this audit.

1. Provision one dedicated Firebase Auth account per device through trusted Admin SDK tooling; set `role=device`, `enabled=true`, and a stable device identifier claim. Never use an admin account.
2. Remove real Wi-Fi and Firebase credentials from version-controlled firmware. Provision credentials securely per device; enable ESP32 flash encryption and secure boot where hardware/operations allow; create a credential rotation and incident-revocation runbook.
3. Configure protected OTA: authenticated OTA at minimum, ideally signed firmware and a controlled update network/process.
4. Replace the permissive root RTDB rules with default deny and explicit device/user claims. Include every inventory path during the compatibility phase.
5. Split shared feeder/control leaves into actor-specific command/configuration/status paths. For example, an admin command request path that the device reads, a device status/result path that users read, and a server/audit command record; avoid both actors overwriting the same Boolean.
6. Decide whether automatic device control may overwrite operator commands. If retained, record controller source, timestamp, and reason in separate device-status/audit fields instead of overwriting desired state silently.
7. Replace sequential telemetry and feeder writes with an atomic, schema-validated batch where the ESP32 library safely supports it, or route writes through a backend. Use server-recognized time when possible and explicitly represent RTC/time-synchronization health.
8. Migrate legacy root `/history`, `/history_meta`, `/aquarium`, and `/alerts` deliberately. Either preserve them with device-only rules or version/move them after Android/report compatibility is tested.
9. Correct the feeder amount unit/schema: distinguish motor steps from grams, or add calibrated, validated unit fields. Update Android labels only after the hardware calibration source is agreed.
10. Add device integration tests: claim expiry/refresh, permission denied, Wi-Fi reconnect, RTC unavailable, partial write failure, schedule persistence, safe feeder failure, and unauthorized command attempts.

## 8. Owner decisions required before rules deployment

1. Is the deployed Firebase Auth account in the ESP32 unique to one device, shared by multiple devices, or also used by humans?
2. Which user role(s), if any, may command pumps and feeder operations? Current Android behavior permits local “farmer” UI actions, but that is not a security policy.
3. Should automatic ammonia/overflow control override manual operator commands, and how should conflicts be logged/resolved?
4. Must legacy root paths remain operational, or can firmware and reports migrate them safely?
5. What exact device count, device identifier, device replacement process, credential rotation interval, and incident response procedure are required?
6. Is a backend/gateway acceptable for operational equipment, or is a restricted direct-RTDB device account the approved risk level?
7. What are the authoritative units/calibration for TDS, turbidity, water level, feed amount, and timestamps?

## 9. Conclusion

The firmware is available and is compatible with a separate restricted device identity only after it receives a distinct Firebase Auth account/claim and RTDB rules explicitly preserve its documented access. Deploying the prior custom-claims user plan without this device policy would block telemetry, schedules, relay control, or feeder operation. Retaining the current root authenticated read/write rule leaves the device account—and any compromised device credential—with full database access.

