
PROJECT: PrawnHub_V2
PATH: C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2

TASK: Audit and prepare a secure Firebase Authentication and RTDB role-based access implementation plan.

READ-ONLY ONLY. Do not modify code, Firebase data, security rules, or cloud configuration.

GOAL
Support two authenticated roles:
- ADMIN: Sign in, view records, add/edit farm weight observations, and access authorized admin features.
- FARMER: Sign in, view farm weight observations, and retain the existing farmer dashboard. No create/edit/delete permissions.

1. AUDIT EXISTING ARCHITECTURE
Inspect:
- firebase/database.rules.json
- LoginActivity, RoleSelectionActivity, SessionStore
- AdminDashboardActivity, ManageUsersActivity
- DashboardActivity, GrowthActivity, SettingsActivity
- All Firebase repositories and classes that read/write RTDB
- Gradle dependencies and existing Firebase/Cloud Functions configuration

Document current authentication, role assignment, user provisioning, and every RTDB path's read/write usage. Verify whether existing admin accounts and farmer flows can migrate safely.

2. ROLE SECURITY DESIGN
Evaluate Firebase Auth custom claims (`admin`/`farmer`) as the preferred authorization method. Explain trusted Admin SDK/Cloud Functions provisioning, required infrastructure, deployment and billing requirements.

Never trust SharedPreferences, client-assigned roles, hidden buttons, or client-written role records as authorization. Never expose service-account credentials in Android.

Plan safe migration of existing admin accounts and authenticated farmer registration/provisioning. Preserve existing accounts and features where possible.

3. DATABASE RULES
The current local rules reportedly allow all authenticated users root-level read/write access. Verify this.

Design least-privilege rules for ALL existing paths, including:
- `/ShrimpHub` sensor data, history, and device controls
- `/growth` culture lifecycle and farm weight observations
- `/settings`
- `/users`
- Other discovered paths

Specify permissions for unauthenticated, admin, farmer, disabled, and unknown users. Prevent role spoofing and unauthorized writes. Ensure nested rules cannot accidentally inherit broad root permissions.

Farm weight target:
`/growth/farm_weight_observations/{observationId}`

Admin: read/create/update; Farmer: read only. Validate schema and audit fields. Do not deploy rules.

4. TESTING
Plan Firebase Emulator tests for:
- Unauthenticated, admin, farmer, disabled, and unknown accounts.
- Role/claim spoofing.
- Farmer attempts to create/edit/delete observations.
- Invalid observation fields and audit metadata.
- Existing sensor, history, control, growth, settings, and dashboard access.
- Regression of existing admin/farmer flows.

5. DELIVERABLE
Create:
`tools/data/firebase_auth_security_implementation_plan.md`

Include:
- Current architecture and confirmed findings.
- Security weaknesses and affected files.
- Recommended role/authentication architecture.
- Admin migration and farmer provisioning.
- Complete RTDB path permission matrix.
- Proposed security rules structure.
- Cloud Functions/Admin SDK requirements.
- Emulator tests.
- Deployment, rollback, and migration sequence.
- Files requiring changes.
- Risks and unresolved decisions.

Clearly separate confirmed facts, recommendations, and unknowns. Do not invent cloud infrastructure or assume local rules match deployed rules.

FINAL: Planning only. No implementation or Firebase changes.
