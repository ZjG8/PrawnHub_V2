Read:
- `tools/data/prawnhub_stage1_implementation_report.md`
- `tools/data/prawnhub_firebase_authorization_design.md`
- `firebase/database.rules.json`
- Existing Firebase configuration and Android database paths.

Implement **PrawnHub Stage 2: Firebase Authorization and Emulator Testing**.

### 1. Trusted account provisioning
- Inspect the existing project structure and Firebase configuration.
- Implement a secure Firebase Admin SDK provisioning service if the repository supports it.
- Support creating/linking admin and farmer Auth accounts and assigning `{role, enabled}` custom claims.
- Restrict provisioning and role changes to trusted administrators.
- Never expose service-account credentials or provisioning privileges to Android or ESP32.
- If deployment configuration is unavailable, implement the source and document setup requirements. Never invent credentials.

### 2. Firebase Realtime Database Rules
Replace blanket authenticated access with default-deny, path-specific rules.

Permissions:
- Admin: monitoring, history, relay commands, manual feeding, settings, thresholds, reports data, and culture lifecycle.
- Farmer: monitoring, history, relay commands, and manual feeding.
- Farmer cannot modify settings, thresholds, user roles, or culture lifecycle.
- Unauthenticated, disabled, and users without valid claims: deny protected access.
- Clients cannot forge device acknowledgements or device-owned status.
- Validate command types, allowed keys, and required fields.
- Do not grant broad parent-level read/write access.

### 3. Emulator tests
Set up Firebase Emulator Rules tests where supported.

Test:
- Unauthenticated access denied.
- Enabled admin permissions.
- Enabled farmer permissions.
- Disabled and no-role users denied.
- Farmer admin-only writes denied.
- Invalid relay keys and malformed commands denied.
- Clients cannot forge device status or feeder acknowledgements.
- Multi-location updates cannot bypass permissions.

### 4. Device integration boundary
The ESP32 still lacks secure production identity. Do not grant it unrestricted RTDB access or reuse an administrator account.

Document which device writes will remain blocked until a gateway or secure device-authentication solution is implemented. Do not break or falsely claim working telemetry.

### 5. Restrictions
- Do not deploy Rules to production.
- Do not modify production Firebase data.
- Preserve Stage 1 changes and unrelated functionality.
- Do not weaken security for backward compatibility.
- Do not claim Emulator tests passed unless they actually ran.
- Do not begin the gateway implementation.

### 6. Verification and report
Run relevant tests, Android unit tests, and `git diff --check`.

Save:
`tools/data/prawnhub_stage2_authorization_report.md`

Include changed files, exact test results, provisioning instructions, permissions matrix, blocked device paths, and deployment blockers.

Stop after Stage 2.