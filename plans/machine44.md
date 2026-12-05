Read `tools/data/prawnhub_system_verification_report.md` and inspect the actual Android authentication flow, farmer access, ESP32 Firebase authentication, database schema, and current Firebase Rules.

**Task: Design the secure Firebase authorization contract.**

1. Identify how admin, farmer, and ESP32 currently authenticate.
2. Identify every database path each identity needs to read or write.
3. Design role- and path-specific Firebase Rules with least-privilege access.
4. Resolve farmer access without allowing unauthenticated database access.
5. Determine a secure ESP32 authentication method without embedding production secrets.
6. Include admin, farmer, ESP32, and unauthenticated access test cases using Firebase Emulator or staging.

**Restrictions:**
- READ-ONLY. Do not modify application, firmware, Firebase, or configuration files.
- Do not assume the ESP32 should share an administrator account.
- Do not weaken security to preserve existing functionality.
- Do not invent credentials or claim tests passed without executing them.

Save the result as `tools/data/prawnhub_firebase_authorization_design.md`. Show the complete design and identify any decisions requiring my approval.