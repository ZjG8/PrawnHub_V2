# Android Navigation and Access Restore Report

## Root cause

The uncommitted Android changes replaced the original role flow with Firebase custom-claim gates. The Farmer selection route had also been changed to launch `LoginActivity`; bypassing that screen alone was insufficient because `DashboardActivity` previously called `FirebaseAuthorization.require` and redirected users without a matching token claim. `GrowthActivity` and `SettingsActivity` were also gated to Admin, removing them from the original Farmer navigation flow. Admin login had changed from checking the signed-in user's `/users/{uid}` role and active status to requiring custom claims.

## Baseline identified

The last committed source snapshot is `b14c1a3` (`Update growth-ui-text-diagram.md`). The relevant files had no later committed access-flow changes; the problematic changes were in the working tree. Comparing them with that snapshot identified the original behavior: Farmer role selection stored `farmer` in `SessionStore` and opened Dashboard; Admin login verified the Firebase user record; Admin Dashboard required both the stored admin role and a Firebase-authenticated user; Growth was not role-gated; Settings selected Farmer/Admin mode from the stored role and signed-in state.

This identifies the repository's last committed implementation as the recovery baseline. The old app was not separately installed or exercised against a live Firebase project during this task.

## Restored behavior

- Farmer role selection enters Dashboard without opening Login.
- Dashboard uses the stored role for admin-only controls; Farmer remains in Farmer mode.
- Growth is reachable from the shared bottom navigation without an Admin-only activity gate.
- Settings uses the original Farmer/Admin mode and retains Farmer bottom navigation.
- Admin login verifies the signed-in user's database role and active status before setting the Admin session and opening Admin Dashboard.
- Admin Dashboard, Reports, and Manage Users retain their Admin session checks.
- Existing Growth ML source, model assets, data, and tests were left unchanged.

## Files changed for recovery

- `app/src/main/java/com/example/prawnhub_v2/RoleSelectionActivity.java`
- `app/src/main/java/com/example/prawnhub_v2/LoginActivity.java`
- `app/src/main/java/com/example/prawnhub_v2/AdminDashboardActivity.java`
- `app/src/main/java/com/example/prawnhub_v2/DashboardActivity.java`
- `app/src/main/java/com/example/prawnhub_v2/GrowthActivity.java`
- `app/src/main/java/com/example/prawnhub_v2/SettingsActivity.java`
- `app/src/main/java/com/example/prawnhub_v2/ReportsActivity.java`
- `app/src/main/java/com/example/prawnhub_v2/ManageUsersActivity.java`

The existing `RoleNavigation` helper and its unit tests were retained and used to verify Farmer-to-Dashboard and Admin-to-Login role routing. Firebase database rules/data, ESP32 firmware, and Growth ML logic were not changed by this recovery.

## Verification

- `testDebugUnitTest`: passed, 51 unit tests total, including the 3 role-navigation tests.
- `assembleDebug`: passed.
- `git diff --check`: passed (Git emitted only existing LF-to-CRLF notices).

## Runtime caveat

The working tree contains Firebase rules that require enabled custom claims for most reads and writes. They were deliberately left unchanged per scope. Therefore the Farmer can open Dashboard, History, Growth, and Settings without a login prompt, but live Firebase data or writes may still be denied unless permitted by those existing rules. Admin live-data operations likewise depend on the claims required by those rules. The Manage Users account mutations remain routed to the secured backend as currently implemented; no database rule was weakened to re-enable direct client writes.
