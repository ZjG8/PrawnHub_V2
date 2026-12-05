The previous security implementation is incomplete. The latest source still contains an empty mutable TRUSTED_ARTIFACT_DIGESTS dictionary, tests directly replace it, nested workflow manifests allow unknown keys, and required adversarial tests are missing.

Fix the actual source and tests:

1. Implement Ed25519 signed artifact manifests using a pinned public key in trusted application code. Keep the private signing key outside the repository and artifact directory.
2. Sign a canonical manifest containing the artifact filename, SHA-256 digest, model identity/version, and approved metadata identity.
3. Verify the signature and artifact digest before joblib.load. Reject altered manifests, invalid signatures, unknown artifacts, and mismatched identities.
4. Create a separate explicit artifact-approval/provisioning procedure. Training must never automatically approve its own artifact.
5. Strictly validate nested workflow manifests with exact keys, types, and target definitions.
6. Add direct tests for ID/version mismatch, wrong targets, missing components, malformed workflows, unknown keys, NaN, infinity, empty, multiple, and nonnumeric predictions, plus invalid signatures and altered manifests.
7. Keep public trust configuration non-caller-controlled. Use test-only keys without weakening production verification.
8. Run the complete ML test suite and regenerate the read-only security audit.

Do not modify Android, Firebase, ESP32, historical datasets, or existing artifacts. Do not train without readiness. Keep everything experimental and not approved for farm decisions.

Report exact changed files, test results, and the artifact provisioning procedure.