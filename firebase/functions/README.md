# Trusted account provisioning

`provisionAccount` is a callable Cloud Function that creates or links an Auth account, assigns the managed claims `role` (`admin` or `farmer`) and `enabled` (boolean), and updates the corresponding `/users/{uid}` profile used by the Android admin list and login checks. Supply exactly one identifier: a valid email to find/create an account, or an existing UID containing only letters, digits, `_`, and `-`. An email and UID may not be combined in one request.

It requires the caller to already have `{ role: "admin", enabled: true }` in their Firebase ID token. Bootstrap the first administrator manually in a locked-down Admin SDK session; do not expose that bootstrap capability to Android, ESP32, source control, or ordinary Firebase users.

Deploy prerequisites:

1. Install dependencies in this directory and authenticate the Firebase CLI to the correct non-production project.
2. Configure Functions deployment in Firebase Console/CLI for this repository and deploy only this function after review.
3. The function targets the existing `prawnhub-a5eca` Realtime Database URL. Use the platform's managed service identity/ADC. Never add a service-account JSON, API secret, or administrator password to this repository.
4. After a role or enabled-state change, users must refresh their ID token or sign in again.

The function intentionally does not set a password or return a credential. It preserves unrelated existing custom claims while replacing only `role` and `enabled`. Account invitations/password resets must use Firebase Auth's approved administrative process.
