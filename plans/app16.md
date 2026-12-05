# Fix Admin Authorization Mismatch — PrawnHub V2

Project:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

Firebase project: `prawnhub-a5eca`

The Admin Firebase Realtime Database record has been verified:

`/users/5Rkg2hTeuidNgzuQpK6EQOatPBJ2`

```json
{
  "role": "admin",
  "status": "active"
}
```

However, Growth Activity displays:

"The authenticated Firebase account is not an active admin."

### OBJECTIVE

Identify and correct the Admin authorization mismatch so the existing authenticated Admin can create a new culture and save the DOC0 measurement.

### 1. Trace the current authenticated UID

Inspect the Growth Activity authorization method.

Check:
- `FirebaseAuth.getInstance().getCurrentUser()`
- The authenticated user's UID.
- Whether the UID equals `5Rkg2hTeuidNgzuQpK6EQOatPBJ2`.
- Whether another Firebase project or FirebaseApp instance is being used.
- Whether the authorization check uses the correct database reference.

Do not assume the expected UID is the runtime UID. Verify it.

### 2. Inspect the user-record lookup

The correct expected lookup is:

`/users/{authenticatedFirebaseUid}`

Expected fields:

- `role = "admin"`
- `status = "active"`

Check for:
- Incorrect database path.
- Incorrect UID.
- Incorrect capitalization.
- Wrong Firebase Database instance.
- Incorrect asynchronous read handling.
- Null or missing values.
- Incorrect string comparison.
- Incorrect assumptions about custom claims.

The existing Realtime Database user record is the authorization source used by the existing rules. Do not introduce a new authorization mechanism.

### 3. Compare with existing Admin login

Inspect the existing LoginActivity and user authorization implementation.

Reuse the established Firebase authentication and user-record verification logic where appropriate.

Do not modify LoginActivity or change the login flow unless absolutely necessary. Prefer fixing the Growth-specific authorization check.

### 4. Implement the smallest safe correction

If the Growth Activity check is inconsistent with the existing Admin authorization implementation, correct only that Growth-specific check.

Preserve:
- Firebase Authentication.
- Admin role and status requirements.
- Existing Firebase security rules.
- Farmer's no-login experience.
- All unrelated app features.

Do not hardcode the supplied UID as an Admin.
Do not bypass Firebase authentication.
Do not make any Firebase path publicly writable.

### 5. Test

Verify:
- The authenticated UID matches the actual Admin UID.
- The user-record lookup returns role=admin and status=active.
- Admin authorization succeeds.
- Admin can save a new culture only when Firebase confirms the write.
- Unauthorized users remain blocked.

If actual Firebase runtime testing is unavailable, clearly report what was verified and what still requires device testing.

### STRICT SCOPE

Only modify Growth Activity-related code necessary to correct the authorization mismatch. Do not change other app screens, authentication behavior, Firebase rules, or existing records.