# Firebase Authentication and RTDB Role-Security Implementation Plan

Date: 2026-11-16  
Scope: read-only architecture/security plan. No code, Firebase data, RTDB rules, cloud configuration, credentials, or firmware was changed.

## Evidence labels

**Confirmed** is supported by the checked repository. **Recommendation** is a proposed design. **Unknown** requires Firebase-console, device, or product-owner confirmation and must not be assumed.

## 1. Confirmed architecture findings

### Authentication and role flow

* The Android module includes Firebase Auth `22.3.1`, Realtime Database `20.3.1`, and Cloud Messaging `23.4.1` in `app/build.gradle.kts`.
* `LoginActivity` signs in with Firebase email/password, then reads `/users/{FirebaseAuth UID}`. Only `role=admin` and `status=active` open `AdminDashboardActivity`; it stores `admin` in `SessionStore`.
* `RoleSelectionActivity` opens the farmer dashboard without Firebase Authentication and stores `farmer` only in `SessionStore`.
* `SessionStore` is unencrypted app-local `SharedPreferences`; it stores one `role` string. It is appropriate only for UI state, not authorization.
* `AdminDashboardActivity` requires local `admin` role plus a non-null Firebase user. `ManageUsersActivity` and `ReportsActivity` check only the local role. `SettingsActivity` exposes its administrative mode from the local role.
* `ManageUsersActivity` creates client-side `/users/{pushKey}` records but the login check looks up `/users/{auth.uid}`. It neither creates Firebase Authentication accounts nor guarantees a UID-role mapping.

### RTDB security

`firebase/database.rules.json` currently grants root read and write to every authenticated user:

```json
{
  "rules": {
    ".read": "auth != null",
    ".write": "auth != null",
    "ShrimpHub": { "history": { ".indexOn": ["timestamp", "param_type"] } }
  }
}
```

This is confirmed in the local file. Its sole nested declaration is an index, not authorization. In RTDB rules, a permissive parent grant cannot be revoked lower in the tree. Therefore a restrictive future child rule will not protect data while the root grants access.

**Unknown:** the checked rule file may not be the deployed rule set. Confirm the Firebase project, RTDB instance, deployed rules, authentication providers, user list, and device credentials before rollout.

### Current RTDB usage

| Path | Current app usage | Current client mutation |
|---|---|---|
| `/ShrimpHub/temperature`, `/tds`, `/turbidity`, `/waterLevel` | Dashboard and admin-dashboard live sensor reads | None found in Android |
| `/ShrimpHub/history` | History, Growth, Dashboard forecast, Reports sensor-history reads | None found in Android |
| `/ShrimpHub/control/{pump}` | Dashboard read/control switches | Dashboard writes pump booleans |
| `/ShrimpHub/feeder` | Dashboard feeder status/read | Dashboard writes `feedNow`; Settings writes schedule/auto-feed fields |
| `/ShrimpHub/sensors_active`, `/sensors_last_update` | Documented firmware fields | None found in Android |
| `/settings` | Dashboard/Growth/Admin Dashboard reads; Settings reads | Settings writes thresholds, notifications, and feeding preferences |
| `/thresholds` | Settings only | Settings writes threshold copies |
| `/growth` | Growth reads active culture/lifecycle data | Growth writes start, reset, harvest, and completed-culture metadata |
| `/users` | Login reads one UID record; dashboard/admin user management reads | Manage Users creates/edits/deletes records |
| `/auth/session` | No reader found | Admin logout writes `logged_out` |

`/growth/farm_weight_observations` does not yet exist in code or local rules.

No repository class abstraction was found; activities call RTDB directly. No Firebase Functions source, Admin SDK source, `firebase.json`, `.firebaserc`, Emulator configuration, or rules test suite was found in the repository.

## 2. Security weaknesses and affected files

| Weakness | Impact | Affected files |
|---|---|---|
| Root-wide authenticated read/write | Any authenticated account can alter sensor/control/growth/settings/users paths | `firebase/database.rules.json` |
| Farmer is unauthenticated | A farmer cannot securely be granted RTDB read-only permissions based on Auth | `RoleSelectionActivity.java` |
| Local role trusted for privileged UI | UI can be bypassed/forged and is unavailable to rules | `SessionStore.java`, `AdminDashboardActivity.java`, `ManageUsersActivity.java`, `ReportsActivity.java`, `SettingsActivity.java`, `DashboardActivity.java` |
| Client user-record creation and arbitrary role changes | A client could assign/alter roles under current rules; push keys conflict with UID lookup | `ManageUsersActivity.java`, `LoginActivity.java` |
| Android writes device command/configuration paths | A final policy must account for farmer/admin/device ownership; blanket denial would break behavior | `DashboardActivity.java`, `SettingsActivity.java` |
| Root `updateChildren()` lifecycle writes | Final rules must permit the exact multi-location updates or activity code must write allowed nodes separately | `GrowthActivity.java`, `SettingsActivity.java` |
| No checked-in rules emulator setup | Authorization changes cannot be demonstrated safely before deployment | repository-wide |

## 3. Recommended role and authentication architecture

### Authorization source

Use Firebase Authentication custom claims as the sole RTDB authorization source:

```text
auth.token.role: "admin" | "farmer"
auth.token.enabled: true
```

Claims are minted only by trusted Firebase Admin SDK code (a Cloud Function, secure backend, or one-time controlled administration script). Android must only request/refresh an ID token and read its claims to shape UI; it must never set claims, ship Admin SDK credentials, or treat `SessionStore`/`/users` as authority.

Use `SessionStore` only as a cached display preference if retained. On every protected screen, obtain the authenticated Firebase user and refreshed ID-token claims; redirect/sign out on a missing, invalid, disabled, or changed claim. Rules remain the final enforcement point.

### Account migration and farmer provisioning

1. Inventory existing Firebase Auth accounts in a secure operator environment. Do not infer identity from existing pushed `/users` nodes.
2. Map each legitimate current administrator to its Firebase Auth UID; preserve its email/account and assign `{ role: 'admin', enabled: true }` with trusted Admin SDK tooling.
3. Create/identify farmer Firebase Auth accounts through an approved onboarding process. Assign `{ role: 'farmer', enabled: true }` before allowing dashboard/observation access.
4. If display profiles are needed, use `/users/{auth.uid}` only for non-authoritative profile data and restrict self-write to safe profile fields; roles/status must remain server-owned or immutable to clients.
5. Replace the anonymous farmer route with a farmer sign-in/onboarding route. Existing Dashboard behavior remains, but it starts only after successful authenticated farmer/admin session validation.
6. Force ID-token refresh after a claim change (`getIdToken(true)`) and require reauthentication/restart as needed. Claims propagate asynchronously; present a clear “account permissions are updating” state rather than assuming instant access.

### Trusted infrastructure requirements

Custom-claim assignment requires a Firebase project with Firebase Authentication and a trusted Admin SDK execution environment. Cloud Functions for Firebase is a suitable choice but requires deployment/project setup and may require a billing-enabled project depending on chosen generation, region, and services. A controlled server/admin script is an alternative for one-time migration, but its service-account credential must live only in a secret manager/locked operator environment and never in this repository or Android APK.

**Unknown:** project billing plan, Functions availability, existing backend, service-account custody, registration policy, email verification policy, password/reset workflow, and who may approve role changes.

## 4. Complete proposed RTDB permission matrix

Legend: R = read, W = limited validated write, — = no access. “Device service” is a non-Android firmware/backend identity and remains an unresolved design; it must not receive an end-user admin claim by default.

| Path | Unauth | Disabled/unknown | Farmer | Admin | Device service | Notes |
|---|---:|---:|---:|---:|---:|---|
| `/ShrimpHub/temperature`, `/tds`, `/turbidity`, `/waterLevel`, sensor status | — | — | R | R | W | Read live dashboard state; device write identity must be separated. |
| `/ShrimpHub/history` | — | — | R | R | W/create-only preferred | Preserve history; Android does not write it. |
| `/ShrimpHub/control` | — | — | R or W only if product-approved | R/W | R/W | Current farmer Dashboard writes pump commands. Decide explicitly whether farmers retain this capability. |
| `/ShrimpHub/feeder` | — | — | R/W only for approved command leaves | R/W configuration | R/W status | Split command, config, and device-status leaves; never permit a user to overwrite device-produced state. |
| `/settings` | — | — | R | R/W validated fields | R only unless required | Admin-only settings mutation. Farmer notification preferences should remain local or move to `/user_preferences/{uid}`. |
| `/thresholds` | — | — | R | R/W validated | R | Existing Settings duplicates threshold values; establish a single source later. |
| `/growth` lifecycle and culture archive | — | — | R | R/W | — | Current Growth UI lets any user start/reset/harvest; restrict UI and rules to admin unless product owner intentionally delegates actions. |
| `/growth/farm_weight_observations/{id}` | — | — | R | R/create/update validated | — | Admin creates/updates; do not allow client delete by default. |
| `/users/{uid}` profile | — | — | R own safe profile only | R profiles; server-owned roles immutable | — | Do not store mutable authorization role/status for rules. |
| `/auth/session` | — | — | — | — | — | Remove/stop writing this non-authoritative logout marker; Firebase Auth sign-out is client-local. |
| `/user_preferences/{uid}` (if added) | — | — | R/W own | R/W own | — | Recommended location for per-user notification choices. |
| Any other path | — | — | — | — | — | Default deny. |

## 5. Proposed RTDB rules structure

This is an implementation blueprint, not a deployable rule file. Write the final valid JSON only after device identity and command ownership are resolved. The root must explicitly deny by omission; do not keep permissive root `.read` or `.write`.

```json
{
  "rules": {
    "ShrimpHub": {
      "history": {
        ".read": "isEnabledUser()",
        "$record": { ".write": "isDeviceWriter()", ".validate": "newData.hasChildren(['timestamp'])" },
        ".indexOn": ["timestamp", "param_type"]
      },
      "temperature": { ".read": "isEnabledUser()", ".write": "isDeviceWriter()" },
      "tds": { ".read": "isEnabledUser()", ".write": "isDeviceWriter()" },
      "turbidity": { ".read": "isEnabledUser()", ".write": "isDeviceWriter()" },
      "waterLevel": { ".read": "isEnabledUser()", ".write": "isDeviceWriter()" },
      "control": { ".read": "isEnabledUser()", ".write": "isEnabledAdmin() || approvedOperatorRule()" },
      "feeder": { ".read": "isEnabledUser()", "feedNow": { ".write": "isEnabledAdmin() || approvedOperatorRule()" }, ".write": "isEnabledAdmin() || isDeviceWriter()" }
    },
    "settings": { ".read": "isEnabledUser()", ".write": "isEnabledAdmin()" },
    "thresholds": { ".read": "isEnabledUser()", ".write": "isEnabledAdmin()" },
    "growth": {
      ".read": "isEnabledUser()",
      "farm_weight_observations": {
        "$id": {
          ".read": "isEnabledUser()",
          ".write": "isEnabledAdmin() && schemaAndAuditAreValid($id)",
          ".validate": "newData.hasChildren(['samplingDate','cultureDay','sampleSize','minWeightG','maxWeightG','reportedRange','originalUnit','samplingMethod','dataSource','createdAt','createdBy','updatedAt','updatedBy','schemaVersion'])"
        }
      },
      "start_date": { ".write": "isEnabledAdmin()" },
      "status": { ".write": "isEnabledAdmin()" }
    },
    "users": {
      "$uid": { ".read": "auth != null && (auth.uid === $uid || isEnabledAdmin())", ".write": "serverOnly()" }
    },
    "user_preferences": { "$uid": { ".read": "auth != null && auth.uid === $uid", ".write": "auth != null && auth.uid === $uid" } }
  }
}
```

RTDB rules language does not support arbitrary helper-function syntax in JSON; `isEnabledUser()`, `schemaAndAuditAreValid()`, and other names above describe expressions that must be expanded into valid RTDB rules or generated from reviewed templates. For observations, the final expression must require: date string, nonnegative integral culture day, positive integral sample size, numeric finite positive `minWeightG <= maxWeightG`, unit `mg|g`, allowlisted method/source/version, immutable `createdBy == auth.uid`, immutable `createdAt`, and `updatedBy == auth.uid`. Timestamps should use `now`/server-timestamp-compatible validation with a narrowly documented tolerance; do not accept arbitrary client audit values.

Rules cannot determine that an ESP32 is trustworthy merely from a static database secret in firmware. **Unknown and blocking:** how ESP32 currently authenticates. Define a distinct device principal, token rotation/revocation, and narrow device-only paths before restricting writes; otherwise a broad end-user rule could break sensor uploads or permit spoofing.

## 6. Farm-weight-specific controls

Target: `/growth/farm_weight_observations/{observationId}`.

* Admin claim + enabled claim: read/create/update only.
* Farmer claim + enabled claim: read only.
* No delete unless a separately approved correction-retention policy requires it; prefer append-only correction/audit behavior.
* Generate unique push keys. Do not derive keys from list index, culture day, or date.
* Require canonical numeric gram bounds and preserve original `mg`/`g` display range. Never store a midpoint as a measured average.
* Require server-controlled/validated `createdAt`, `createdBy`, `updatedAt`, and `updatedBy`.

## 7. Emulator test plan

Add a Firebase Emulator Suite configuration, RTDB rules tests, and Auth-token fixtures before any rules deployment.

| Test identity | Required assertions |
|---|---|
| Unauthenticated | Cannot read/write any protected path, including observations. |
| Enabled admin claim | Can read dashboard paths; valid observation create/update succeeds; invalid schema/audit spoof fails; permitted settings/growth actions follow final policy. |
| Enabled farmer claim | Reads dashboard/history/growth/observations; cannot create/update/delete observations, roles, settings, thresholds, growth lifecycle, or unapproved controls. |
| Disabled admin/farmer claim | Cannot read/write protected data despite role value. |
| Unknown/no-role authenticated user | Cannot read/write protected data. |
| Spoofed client `/users` role | Cannot elevate role or gain rules access. |
| Device principal | Can write only explicitly allowed sensor/history/status leaves; cannot read/write user, settings, observations, or control configuration unless explicitly granted. |

Also test: malformed observation fields, reversed/nonpositive bounds, changed `createdBy`/`createdAt`, mismatched `updatedBy`, unauthorized deletion, attempted parent/root multipath write, actual Dashboard pump/feeder behavior, Settings multipath update, Growth start/harvest/reset update, history pagination/query index behavior, and permission-denied UI states.

## 8. Deployment, rollback, and migration sequence

1. Back up/export current deployed RTDB rules and document live paths; do not treat this repository copy as proof of deployment.
2. Inventory Auth users and user-record inconsistencies; choose a controlled account-mapping owner.
3. Implement trusted claim provisioning and audit logs outside the Android app; create a break-glass admin procedure with multi-person approval.
4. Add Emulator config/rules tests and make all target policy tests pass against a staging Firebase project.
5. Update Android to authenticate farmers, refresh claims, gate UI with claims, handle permission denial, and replace direct user-role management with a trusted administrative workflow.
6. Refactor direct RTDB calls as needed so Growth/Settings multipath writes satisfy the new rules and device/user responsibilities are clear.
7. Deploy rules to staging; exercise real admin, farmer, disabled, unknown, and device identities. Verify sensor uploads and dashboard operations before production.
8. Assign claims to existing administrators and provision farmer accounts. Do not remove legacy access until each expected user can authenticate and has refreshed claims.
9. Deploy production rules during a monitored window with the prior rules exported for rollback. Monitor permission denials, auth failures, sensor publishing, pump/feeder commands, and Growth/Settings writes.
10. Roll back only to the immediately prior reviewed rule version if a critical compatibility failure occurs; never restore a broad rule merely to avoid investigating a failure. Reconcile any partial account migration and rotate compromised device credentials if applicable.

## 9. Files requiring changes during later implementation

| Area | Expected files/new assets |
|---|---|
| Android authentication | `LoginActivity.java`, `RoleSelectionActivity.java`, `SessionStore.java`, protected activities, new claim/session helper and tests |
| Android authorization UI | `DashboardActivity.java`, `GrowthActivity.java`, `SettingsActivity.java`, `AdminDashboardActivity.java`, `ManageUsersActivity.java`, `ReportsActivity.java` |
| RTDB security | `firebase/database.rules.json`, Firebase Emulator config, rules test project |
| Trusted provisioning | New, separately protected Cloud Functions/backend/admin-tool project; never Android sources or APK assets |
| Farm observations | New model/repository/activity/layout/tests introduced only after authorization is proven |

## 10. Risks and unresolved decisions

* The ESP32/device authentication method is not visible in the Android repository. It is unsafe to deploy restrictive rules without designing its identity and narrow write permissions.
* Existing controls let the farmer dashboard write pumps and feed commands. Product owner must explicitly decide farmer operational authority.
* Firebase custom claims require a trusted provisioning path and token-refresh UX; claims are not a self-service registration mechanism.
* Current `/users` records may not correspond to Auth UIDs. Do not bulk-delete or overwrite them during migration.
* Rule changes could interrupt sensors, feeder, controls, dashboards, and lifecycle writes. Staging emulator/device validation is mandatory.
* `auth/session` is not a reliable global logout control. Firebase Auth session revocation, password reset, disable-user, and token expiry policy need an operations decision.
* RTDB rules cannot provide full audit immutability or complex cross-record uniqueness. Use trusted backend processes for privileged migration, claim changes, and stronger audit requirements.
* The local repository has no verified deployed configuration, cloud billing state, Firebase project identifier review, or Functions environment. These must be confirmed before implementation.

