Inspect the Firebase Realtime Database security rules for PrawnHub V2.

The Android GrowthActivity Admin verification now uses:

`/users/{authenticatedUid}/role == "admin"`
`/users/{authenticatedUid}/status == "active"`

However, the current checked-in culture-write rules reportedly require:

`auth.token.role == "admin"`
`auth.token.enabled == true`

DIAGNOSTICS ONLY. Do not modify or deploy anything.

1. Locate the Firebase Realtime Database rules file in the project.
2. Identify the exact rule governing `/growth/cultures/{cultureId}`.
3. Determine whether it uses custom token claims or `/users/{auth.uid}` records.
4. Check whether the `/users/{uid}` records are protected from client modification under the current rules.
5. Compare the checked-in rules with any available Firebase deployment configuration.
6. Do not claim that checked-in rules match deployed rules unless deployment state is actually verified.
7. Recommend the smallest secure correction consistent with the existing Admin login authorization.
8. Report the exact file and rule that would need changing.

Do not modify Java files, Firebase data, security rules, or unrelated application features.