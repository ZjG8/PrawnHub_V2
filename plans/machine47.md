Fix the PrawnHub Stage 2 Firebase Emulator test initialization failure.

**Evidence:** `npm run test:emulator` successfully starts the Realtime Database Emulator, but all six tests fail with:

`FirebaseError: No Firebase App '[DEFAULT]' has been created - call initializeApp() first`

File: `firebase/rules-tests/database.rules.test.cjs`

Tasks:
1. Inspect the test file, `package.json`, installed Firebase SDK versions, and Emulator configuration.
2. Correct Firebase App initialization and authenticated/unauthenticated test database setup. Prefer the compatible `@firebase/rules-unit-testing` approach if appropriate.
3. Ensure every test uses the intended Emulator instance and the checked-in `firebase/database.rules.json`.
4. Preserve all six existing security test scenarios and their expected permission outcomes.
5. Do not weaken or rewrite security rules just to make tests pass.
6. Do not deploy Rules or access production Firebase.
7. Do not run `npm audit fix` or `npm audit fix --force`; report the 42 existing dependency vulnerabilities separately.

Run:
`npm run test:emulator`

Save the results to `tools/data/prawnhub_stage2_emulator_fix_report.md`.

Report the exact passing/failing test count and any remaining issues. Do not claim success unless all tests actually execute.