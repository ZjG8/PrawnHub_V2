# PrawnHub Stage 2 Emulator Test Initialization Fix

**Date:** 2026-11-18  
**Scope:** local Firebase Realtime Database Emulator only. No Rules were deployed and no production Firebase project or data was accessed.

## Cause and correction

The test helpers passed `RulesTestContext.app` to the modular `getDatabase()` API. That object is not the modular SDK's initialized default app, which caused every test to fail with `No Firebase App '[DEFAULT]' has been created`.

`database.rules.test.cjs` now uses the supported `RulesTestContext.database()` accessor for both authenticated and unauthenticated contexts. This creates the intended initialized, emulator-bound database client for each test identity. The test helper continues to load the checked-in `firebase/database.rules.json` through `initializeTestEnvironment`.

The root multi-location update test was also corrected to use the compat SDK's valid root reference (`database.ref()`), rather than the invalid empty path (`database.ref('')`). No security Rule was weakened or rewritten for this fix.

## Verification

Command executed from `firebase/rules-tests`:

```text
npm run test:emulator
```

Result: **6 passing, 0 failing**.

Covered scenarios:

1. Unauthenticated protected reads and writes are denied.
2. Enabled admin valid settings writes succeed; malformed settings writes fail.
3. Enabled farmer relay/feed requests succeed; device status and feeder acknowledgements cannot be forged.
4. Disabled and no-role identities are denied.
5. Farmer admin-only writes and role changes are denied.
6. Invalid relays, malformed commands, and a multi-location bypass are denied.

The Firebase client emitted `permission_denied` warnings for expected negative assertions. The command exited successfully with code 0.

## Remaining issues

- Firebase CLI reports that the local session is not authenticated. This did not affect the local Database Emulator test run and does not authorize any deployment.
- The Firebase Emulator reports a shutdown `SIGKILL` after its successful `emulators:exec` lifecycle; its test command exited 0.
- The test dependency installation has **42 existing dependency vulnerabilities**, per the Stage 2 task evidence. No `npm audit fix` or `npm audit fix --force` was run. Dependency remediation needs a separately reviewed upgrade task.
