Read:
- `tools/data/prawnhub_firebase_authorization_design.md`
- `tools/data/prawnhub_system_verification_report.md`

Implement **Stage 1 of the PrawnHub security migration**.

### A. Android authentication
1. Require Firebase Authentication for both admin and farmer.
2. Replace farmer's unauthenticated dashboard entry with Firebase sign-in.
3. Use Firebase custom claims (`role`, `enabled`) as the authorization source.
4. Support only enabled `admin` and `farmer` claims.
5. Refresh ID tokens when checking claims.
6. Reject missing, disabled, or invalid claims.
7. Keep farmer access to monitoring, history, pump/filter/aerator controls, and manual feeding.
8. Restrict settings, thresholds, user management, and culture lifecycle management to admins.
9. Never trust `SessionStore` or `/users` as authorization evidence.

### B. Shared control contract
Standardize Android, schema, and firmware control names:
- `pump1`
- `pump2`
- `filter`
- `aerator`

Remove Android's `pump3`/`pump4` mismatch. Ensure farmer and admin commands use the same validated command paths. Separate requested commands from device-reported status; never let Android claim that a relay operation succeeded before device acknowledgement.

### C. Safety and testing
- Inspect all affected source files before editing.
- Add/update unit tests for role checks, unauthorized access, control-key mapping, and command validation.
- Preserve unrelated functionality and existing data.
- Do not change deployed Firebase Rules or database data.
- Do not add production credentials, service-account keys, or hardcoded secrets.
- Do not invent a custom-claims provisioning mechanism. Document the backend provisioning requirement if it is not implemented.
- Do not claim live Firebase or hardware verification.

### D. Completion
Run:
`.\gradlew.bat testDebugUnitTest`
`.\gradlew.bat assembleDebug`
`git diff --check`

Save:
`tools/data/prawnhub_stage1_implementation_report.md`

Report changed files, test results, remaining blockers, migration risks, and manual verification requirements. Do not begin Stage 2.