# PrawnHub Firebase Authorization Design

**Date:** 2026-11-18  
**Scope:** design only. This document does not change the Android app, firmware, Firebase configuration, deployed Rules, credentials, or data.

## Decision summary

Use Firebase Authentication custom claims as the sole authorization input for RTDB Rules. End users receive `role` (`admin` or `farmer`) and `enabled: true` claims from a trusted Admin SDK service; local `SessionStore` and `/users` data are never authorization sources. Require both admin and farmer users to authenticate. Do not authenticate the ESP32 as an administrator or put a reusable production credential on it: route device traffic through a device gateway (recommended), or issue a short-lived, device-scoped custom token only after hardware-backed device authentication.

The checked-in `firebase/database.rules.json` currently grants all authenticated users root read/write. It must not be combined with restrictive child rules: RTDB parent grants cannot be revoked below the grant. The final policy must default-deny at the root.

## Evidence from the repository

| Identity | Current behavior | Evidence | Security result |
|---|---|---|---|
| Admin | Email/password Firebase Auth, then `/users/{auth.uid}` must say `admin` and `active`. | `LoginActivity.java` | Authenticated, but Rules ignore role/status. |
| Farmer | The role selector stores `farmer` in local `SessionStore` and opens the dashboard without Firebase Auth. | `RoleSelectionActivity.java` | Not eligible for secure RTDB access; local storage is not an authorization boundary. |
| ESP32 | Uses `Firebase_ESP_Client` email/password fields (`USER_EMAIL`, `USER_PASSWORD`) which are placeholders; it also contains an API key and database URL. | `firmware/shrimphub_esp32/shrimphub_esp32.ino` | No production-safe device identity is implemented. |
| Current Rules | Root `.read` and `.write` are `auth != null`. | `firebase/database.rules.json` | Every authenticated user can read/change all paths. |

`ManageUsersActivity` creates pushed `/users` records and lets the client modify `role`, `status`, and delete them, while login looks up `/users/{auth.uid}`. This is neither an Auth-account provisioning workflow nor a safe role-management workflow. `auth/session` is only a client-written marker and must not be used for logout or authorization.

## Required RTDB access contract

`enabledUser` below means `auth != null && auth.token.enabled == true && (auth.token.role == 'admin' || auth.token.role == 'farmer')`; `admin` additionally requires `auth.token.role == 'admin'`.

| Path | Admin | Farmer | Device gateway | Unauthenticated, disabled, or no-role user |
|---|---|---|---|---|
| `/ShrimpHub/{temperature,tds,turbidity,waterLevel,sensors_active,sensors_last_update}` | Read | Read | Write only | Deny |
| `/ShrimpHub/history/{id}` | Read | Read | Create only; validate schema | Deny |
| `/ShrimpHub/control/{pump1,pump2,filter,aerator}` | Read/write boolean commands | Read only unless the owner approves farmer command authority | Read only; gateway may write derived device state at a separate path | Deny |
| `/ShrimpHub/feeder/commands/{id}` (proposed) | Read/create validated command | Read only unless approved | Read/consume; gateway writes acknowledgement/status | Deny |
| `/ShrimpHub/feeder/config` | Read/write validated schedule/config | Read | Read | Deny |
| `/ShrimpHub/feeder/status`, `/feedLogs/{id}` | Read | Read | Write/create only | Deny |
| `/settings`, `/thresholds` | Read/write validated fields | Read | Read only where required | Deny |
| `/growth` lifecycle/archive | Read/write only lifecycle leaves, with validation | Read | Deny | Deny |
| `/users/{uid}` | Read non-sensitive profiles as necessary; no client role/status write | Read/write own safe profile only | Deny | Deny |
| `/user_preferences/{uid}` (proposed) | Own record; admin only through trusted support workflow | Own record | Deny | Deny |
| `/alerts`, `/aquarium` legacy paths | Do not grant until migrated and explicitly classified | Do not grant | Do not grant | Deny |
| all other paths, including `/auth/session` | Deny | Deny | Deny | Deny |

The current dashboard writes `/ShrimpHub/control/*` and `/ShrimpHub/feeder/feedNow`; Settings writes feeder settings and `/settings`/`/thresholds`; Growth performs root-level multi-location updates. They will require refactoring to the proposed leaf contract before restrictive Rules are deployed. In particular, RTDB Rules evaluate a multi-location update as a whole, so every affected leaf must be authorized and valid.

### Complete observed path inventory

This inventory is intentionally broader than the target contract: every legacy path must either be migrated and removed or receive an explicit reviewed policy before Rules are tightened.

| Principal | Reads | Writes |
|---|---|---|
| Android admin/farmer dashboard | `/settings`; `/ShrimpHub/control`, `/feeder`, `/temperature`, `/tds`, `/turbidity`, `/waterLevel`, `/history` | `/ShrimpHub/control/{pump1,pump2,pump3,pump4}`; `/ShrimpHub/feeder/feedNow` |
| Android Settings (admin UI) | `/settings`, `/thresholds`, `/ShrimpHub/feeder` | fields below `/settings`, `/thresholds`, and `/ShrimpHub/feeder/{autoFeedEnabled,feedTime,feedIntervalHours,feedHour1,feedMinute1}` via root update |
| Android Growth | `/settings`, `/growth`, `/ShrimpHub/history` | `/growth/{start_date,status,harvested_at,completed_cultures/*,reset_cultures/*}` via root update |
| Android history/reports/admin dashboard | `/ShrimpHub/history`; admin dashboard also `/ShrimpHub` and `/settings` | `/auth/session` logout marker (remove; it has no authorization value) |
| Android login/manage users | `/users/{auth.uid}`; management reads `/users` | client mutates `/users/{pushKey or uid}` including role/status/delete (replace with trusted service) |
| Firmware | `/settings/*`; `/ShrimpHub/feeder/*`, `/ShrimpHub/schedule/*`, `/ShrimpHub/control/{pump1,pump2,filter,aerator,feed,motor_trig}`; `/history_meta/next_id` | `/ShrimpHub` telemetry/status/history/feedLogs/control/feeder leaves in the table; legacy `/aquarium/*`, `/history/log_*`, `/history_meta/next_id`, and `/alerts/*` |

The Android `pump3`/`pump4` names do not match firmware `filter`/`aerator`; the schema also does not fully match firmware. This is both a safety and authorization migration blocker: do not grant a broad control subtree simply to preserve the mismatch.

## Authentication and provisioning design

1. A trusted backend, Cloud Function, or locked-down operator tool using the Firebase Admin SDK creates/links Auth accounts and assigns claims such as `{ role: 'admin', enabled: true }`. It keeps service-account material out of the APK, firmware, and repository.
2. Android signs in both roles using Firebase Auth. Each protected screen refreshes the ID token and checks its claims for UX only; RTDB Rules make the enforcement decision. On a missing, disabled, or changed claim, sign out or show access denied. Claim changes need `getIdToken(true)` and may take time to propagate.
3. `/users/{uid}` is an optional non-authoritative profile record keyed exactly by Auth UID. Clients cannot write role, enabled/status, or any claim-like field. Replace client-side user creation/role edits with the trusted provisioning workflow.
4. Replace the unauthenticated farmer route with farmer sign-in/onboarding. There is no safe Rules expression that can turn `SessionStore` into a Firebase identity.

## ESP32 design

**Recommended:** ESP32 talks only to a dedicated gateway/API over TLS, using a per-device certificate/private key held in a secure element where feasible. The gateway authenticates and authorizes the device, performs RTDB writes with Admin SDK credentials, validates telemetry and command acknowledgements, logs actions, rate-limits, and exposes only the narrow paths in the table. The ESP32 never has Firebase admin credentials, an administrator user/password, or unrestricted RTDB access.

If direct RTDB is a hard requirement, a trusted provisioning service must authenticate the individual device (prefer mutual TLS plus secure-element key) and mint a short-lived Firebase custom token whose claims identify one device and permitted pond. The firmware exchanges it only at runtime, refreshes before expiry, and accepts rotation/revocation. This has residual device-token risk and is less suitable than a gateway. An API key is an identifier, not a device secret; Wi-Fi credentials, Firebase email/password, and a long-lived custom token are not acceptable production device credentials.

Neither option should reuse an admin account. Separate commands from status: users create a validated command record; the device/gateway acknowledges and records results in device-owned status/log paths. This prevents a user from forging successful execution or changing feeder state directly.

## Rules blueprint (not deployable as written)

The final `database.rules.json` must be generated as valid RTDB JSON expressions (Rules have no user-defined helper functions). Its shape should be:

```text
root: no .read or .write grant
ShrimpHub:
  telemetry leaves: read = enabledUser; write = gateway/device principal only
  history/$id: read = enabledUser; write = gateway/device principal and new record only
  control/$key: read = enabledUser; write = admin and boolean/allowlisted key
  feeder/commands/$id: user create only with type/range/timestamp validation;
                       device/gateway may update acknowledgement fields only
  feeder/status and feedLogs: enabledUser reads; device/gateway writes
settings, thresholds: enabledUser reads; admin writes with type/range validation
growth: enabledUser reads; admin-only validated lifecycle writes
users/$uid: owner/admin reads as needed; only trusted service writes role/status
user_preferences/$uid: auth.uid == $uid reads/writes safe preference fields
```

Rules must validate allowlisted keys and types, finite numeric limits, timestamps, immutable creator fields, and create-vs-update semantics. Avoid grants at `/ShrimpHub`, `/growth`, or root when child permissions differ. RTDB Rules cannot safely implement privileged account provisioning, irreversible audit trails, or complex command processing; those belong in the trusted service.

## Emulator/staging acceptance tests

No Emulator configuration or Rules test suite is present in this repository, so none of these tests has been executed. Before deployment, add Firebase Emulator Suite Rules tests and run the same cases against staging:

| Identity/case | Expected result |
|---|---|
| Unauthenticated | All protected reads/writes denied, including root/parent multipath writes. |
| Enabled admin | Can read permitted monitoring data; valid settings, lifecycle, and approved command writes succeed; malformed/out-of-range writes fail. |
| Enabled farmer | Monitoring/history/growth reads succeed; writes to settings, thresholds, profiles of others, growth lifecycle, roles, and unapproved controls fail. |
| Disabled admin/farmer and authenticated no-role user | All protected reads/writes denied. |
| Client attempts `/users/{uid}/role`, `status`, or another user profile | Denied; changing a database profile never changes claim-based access. |
| Device/gateway identity | Can write only telemetry, create-only history, and its own feeder status/log leaves; cannot read/write users, settings, thresholds, growth, or end-user command ownership. |
| Command integrity | User cannot mark a command completed; device cannot alter user identity/command payload; replay, bad type, bad range, and cross-pond access fail. |
| App compatibility | Exercise dashboard controls, manual feed acknowledgement/timeout, Settings `updateChildren`, Growth start/reset/harvest, history query indexes, and permission-denied UI. |

## Rollout sequence

1. Export deployed Rules and inventory live paths/Auth accounts; the local rule file is not proof of the deployed state.
2. Obtain the decisions below, establish trusted claim/device provisioning, and map existing users to Auth UIDs without bulk overwrites.
3. Implement Android farmer authentication, claim refresh/gating, command/status split, and removal of client role management.
4. Implement gateway or direct-device token lifecycle; rotate any credential that was ever used in firmware.
5. Add Rules, Emulator tests, and staging tests. Validate with real admin, farmer, disabled, unknown, and device identities.
6. Deploy during a monitored window. Keep the prior reviewed Rules export for rollback, but never restore broad authenticated root access as a compatibility shortcut.

## Approval decisions required

1. May farmers issue pump/aerator/filter or manual-feeding commands, or are they monitoring-only?
2. Is a gateway service acceptable (recommended), or is direct ESP32-to-RTDB required despite its stronger provisioning requirements?
3. Who is the trusted owner for Auth account provisioning, role changes, device enrollment, credential rotation, and break-glass administration?
4. What pond/device tenancy model and retention/audit requirements apply? The current schema is single-pond and has legacy `/aquarium` and `/alerts` writers that need an explicit migration decision.
5. Which current `/settings`, `/thresholds`, and feeder fields are the canonical schema? The firmware and Android already use partially different paths.
