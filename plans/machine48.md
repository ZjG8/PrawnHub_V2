Audit and test the PrawnHub Stage 2 trusted Firebase account provisioning function.

Inspect:
- `firebase/functions/src/index.js`
- `firebase/functions/package.json`
- `firebase/functions/README.md`
- `firebase/database.rules.json`
- Existing provisioning-related tests.

Verify:
1. Only an authorized, trusted administrator can provision accounts or change custom claims.
2. An ordinary farmer cannot grant admin privileges.
3. Invalid roles, UIDs, email addresses, and enabled values are rejected.
4. The function cannot modify arbitrary users or expose service-account credentials.
5. Existing account claims are handled safely.
6. First-admin bootstrap is documented and cannot be invoked by an unauthenticated caller.
7. Errors do not leak secrets or sensitive account information.

Add automated tests for the relevant authorization and validation cases. Use local mocks or emulators where practical.

Do not deploy functions, access production Firebase, create real accounts, or change deployed data. Do not invent credentials.

Run the available function tests and report exact results. Save findings to `tools/data/prawnhub_provisioning_security_audit.md`. Do not begin the gateway implementation.