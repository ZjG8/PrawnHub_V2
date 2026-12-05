# PrawnHub Stage 2: Firebase Authorization and Emulator Testing

**Date:** 2026-11-18  
**Scope:** checked-in authorization source and local emulator harness only. No Firebase Rules were deployed and no production Firebase data was accessed or changed.

## Implemented source

- `firebase/database.rules.json` now defaults to deny and grants only specific, claim-protected leaves.
- Enabled `admin` and `farmer` claims can read monitoring, history, relay request/status, and feeder status. Both can submit only allowlisted boolean relay requests and a `feedNow: true` request.
- Only enabled admins can change allowlisted, validated settings, thresholds, feeder scheduling, and growth lifecycle fields.
- `/users` is read-only to clients; claims and roles cannot be written by a client.
- Device-owned state (`control/status`, feeder acknowledgement/status/logs, telemetry, and history) is blocked to all current client identities, preventing acknowledgement forgery.
- `firebase/functions/src/index.js` provides a trusted Admin SDK callable provisioning source. It is server-only and does not embed credentials.
- `firebase.json` and `firebase/rules-tests/database.rules.test.cjs` set up a Realtime Database Emulator Rules suite.

## Permissions matrix

| Capability | Enabled admin | Enabled farmer | Disabled/no-role/unauthenticated |
|---|---|---|---|
| Monitoring and history read | Allow | Allow | Deny |
| Relay request (`pump1`, `pump2`, `filter`, `aerator`) | Allow | Allow | Deny |
| Manual feed request | Allow | Allow | Deny |
| Device status/feeder acknowledgement write | Deny | Deny | Deny |
| Settings, thresholds, feeder schedule | Allow, validated | Deny | Deny |
| Growth lifecycle and reports data | Allow | Deny | Deny |
| Roles and user records | Deny | Deny | Deny |

## Provisioning

Deploy the function only after a reviewer bootstraps the first administrator through a locked-down Admin SDK environment. The function's README contains the required setup. It accepts an existing UID or email, role, and enabled flag; it never accepts or emits passwords/credentials. Android and ESP32 must never receive service-account material or provisioning authority.

## Device boundary and rollout blocker

The current ESP32 has no secure production identity. Therefore it remains blocked from telemetry, history, relay status, feeder status, feeder acknowledgement, and feed-log writes once these Rules are deployed. This is deliberate: do not deploy these Rules to production until a gateway or secure, device-scoped authentication/token design is implemented and staged. The Stage 2 work does not begin that gateway implementation.

Existing Android code also reads some parent paths and the firmware uses legacy paths. It must be migrated to the leaf-level contract and tested against staging before deployment. No backward-compatible broad grant was added.

## Verification

- JSON syntax validation: passed for `firebase/database.rules.json` and `firebase.json` using `python -m json.tool`.
- Firebase Emulator Rules suite: configured but not executed. The first local run correctly stopped because the Firebase CLI executable was unavailable; a successful emulator result is not claimed.
- Android unit tests/build: a new invocation was attempted, but it did not complete within the available Gradle execution window. Existing test XML reports have zero failures/errors, but that is not a fresh Stage 2 pass.
- `git diff --check`: passed (only pre-existing line-ending warnings were emitted).

Run after installing the test dependencies and Firebase Emulator:

```text
cd firebase/rules-tests
npm install
npm run test:emulator
```

No emulator pass is claimed until that command completes successfully.
