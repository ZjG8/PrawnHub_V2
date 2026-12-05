# Codex Task: Fix PrawnHub Admin Authorization for New Culture Creation

## Objective

Fix the Firebase authorization mismatch preventing an authenticated, active Admin from creating a new culture and saving its DOC0 initial measurement.

The current Android implementation verifies Admin access using:

`/users/{authenticatedUid}/role == "admin"`

and

`/users/{authenticatedUid}/status == "active"`

However, the checked-in Realtime Database rules use custom token claims:

- `auth.token.role == "admin"`
- `auth.token.enabled == true`

Align the Growth culture authorization rules with the existing `/users/{uid}` Admin authorization method.

## Project

`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

Relevant files:

- `firebase/database.rules.json`
- `firebase.json`
- `app/src/main/java/com/example/prawnhub_v2/GrowthActivity.java`

## Strict scope restrictions

1. Modify only `firebase/database.rules.json` and Growth-specific files if a code correction is genuinely necessary.
2. Do not modify LoginActivity, SessionStore, RoleSelectionActivity, DashboardActivity, HistoryActivity, SettingsActivity, AdminDashboardActivity, or unrelated screens.
3. Do not modify ESP32 firmware, sensor logic, existing Firebase sensor paths, or unrelated database rules.
4. Do not change the existing Admin login process.
5. Do not introduce a new authentication system.
6. Do not remove existing security validation or lifecycle restrictions.
7. Do not delete, reset, migrate, or overwrite existing Firebase records.
8. Do not deploy Firebase rules automatically.

## Required implementation

### 1. Update Growth culture authorization

Inspect the complete existing rules before editing.

For the following Growth operations, replace custom-claim-based Admin authorization with checks against the authenticated user's protected database record:

- Creating `/growth/cultures/{cultureId}`
- Appending `/growth/cultures/{cultureId}/measurements/{measurementId}`
- Updating the culture `status`
- Updating `harvested_at`
- Updating `reset_at`

The Admin authorization condition should require:

- `auth != null`
- `root.child('users').child(auth.uid).child('role').val() == 'admin'`
- `root.child('users').child(auth.uid).child('status').val() == 'active'`

Preserve the existing validation expressions, field restrictions, ID checks, append-only requirements, and allowed status transitions.

Do not weaken the rules to allow every authenticated user to write.

### 2. Verify `/users/{uid}` access rules

The current `/users/{uid}` rules have `.write: false`, which must remain unchanged.

Inspect the `.read` authorization condition carefully.

The Growth Activity must be able to verify the authenticated Admin's role and status without requiring a custom token claim that may be missing.

Make only the smallest safe adjustment needed to permit an authenticated user to read their own authorization record, if the current read condition prevents that.

Do not grant public access to user records.

Do not allow clients to modify their own role or status.

### 3. Check Firebase rule inheritance

Inspect parent and child rules to ensure:

- No parent `.write` rule unintentionally bypasses the Growth-specific authorization.
- Existing validation and restrictions remain effective.
- The new authorization condition applies to the intended Growth operations only.

Remember that Firebase Realtime Database rules cascade: a granted parent write cannot be revoked by a more restrictive child rule.

### 4. Preserve Growth Activity behavior

Keep the existing Admin verification in `GrowthActivity.java` consistent with the database rules.

The app must:

- Use the currently authenticated Firebase UID.
- Never hardcode the supplied Admin UID.
- Verify `role = admin` and `status = active`.
- Save a new culture and its actual initial DOC0 measurement.
- Mark the culture active only after Firebase confirms successful persistence.
- Prevent duplicate submissions.
- Display the actual Firebase error when a write fails.

Do not report success before Firebase confirms the write.

Farmer access must remain unchanged. Do not give unauthenticated Farmer sessions direct write access to protected Growth records. If a secure backend is needed for Farmer culture creation, report that separately instead of implementing an insecure workaround.

### 5. Preserve existing data and features

Do not alter:

- Previous culture and harvest records.
- Existing growth measurements.
- DOC63 historical measurement and harvest information.
- Growth charts, estimates, and harvest evaluation.
- Dashboard, History, Settings, and sensor data.
- `/ShrimpHub/history` and `/ShrimpHub/feedLogs`.
- ESP32 firmware or Firebase sensor paths.

Do not reuse the old culture's start date or measurements for a new culture.

## Verification

After implementation:

1. Validate `firebase/database.rules.json` as valid JSON.
2. Review the final Growth rules and confirm the existing validation expressions remain intact.
3. Check for parent-level write permissions that could bypass the new restrictions.
4. Run `assembleDebug`.
5. Run `git diff --check`.
6. Review the complete diff and list every modified file.
7. Explain how the new rules authorize an active Admin and deny inactive or non-Admin users.
8. State clearly that local rules have not been deployed and live Firebase behavior has not been verified.

## Final report

Provide:

- Root cause addressed.
- Exact rules changed.
- Whether `/users/{uid}` read access needed adjustment.
- Confirmation that `/users/{uid}` writes remain prohibited.
- Build and validation results.
- Modified file list.
- Any remaining limitations.

**Important:** Implement the smallest secure correction. Do not deploy rules, modify unrelated files, or claim live Firebase verification.