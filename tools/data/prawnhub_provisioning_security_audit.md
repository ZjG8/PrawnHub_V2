# PrawnHub trusted provisioning security audit

**Date:** 2026-11-18  
**Scope:** `firebase/functions` source and isolated local unit tests. No Functions deployment, production Firebase access, real Auth account creation, or data changes occurred.

## Findings and remediation

| Control | Result |
|---|---|
| Trusted administrator required | Pass. The callable handler requires `auth.token.role === "admin"` and `auth.token.enabled === true` before accessing Admin Auth. |
| Farmer/unauthenticated privilege escalation | Pass. Both are rejected with `permission-denied`; test verifies Admin Auth is not called. |
| Input validation | Pass. Only `admin`/`farmer`, boolean `enabled`, valid email or constrained UID, and exactly one identifier are accepted. |
| Ambiguous account targeting | Fixed. A request cannot supply both UID and email, preventing an email from being silently ignored while another account is modified. |
| Existing custom claims | Fixed. Unrelated existing claims are preserved immutably; only the managed `role` and `enabled` fields are replaced. |
| Sensitive error exposure | Pass. unexpected Admin Auth lookup failures return the generic `internal` message `Account provisioning failed.` |
| Credentials/service account exposure | Pass. The source uses managed `initializeApp()` identity and contains no service-account JSON, secret, password, or credential return path. |
| First-admin bootstrap | Pass/documented. The callable function rejects unauthenticated callers; the README requires a manual, locked-down Admin SDK bootstrap for the first administrator. |

An enabled administrator can intentionally provision or modify any valid existing account by UID, or create/find one by email. That is the function's scoped administrative capability, not a client capability; Farmers and unauthenticated callers cannot invoke it successfully.

## Automated tests

Executed in `firebase/functions`:

```text
npm test
```

Result: **5 passing, 0 failing**.

Tests use local module mocks for `firebase-admin` and `firebase-functions`; no Firebase project, emulator, network identity, real account, or credential is used.

## Remaining operational requirements

- Bootstrap the first enabled admin only through a locked-down Admin SDK environment.
- Review and deploy the Function only to a non-production/staging project first; this task did not deploy it.
- Claim changes require the affected client to refresh its ID token/sign in again.
- The secure ESP32 gateway/device-identity implementation remains out of scope and was not started.
