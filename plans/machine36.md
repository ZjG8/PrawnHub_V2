Resolve the remaining PrawnHub ML inference security audit findings.

Inspect the current implementation before editing.

1. Replace the empty mutable TRUSTED_ARTIFACT_DIGESTS dictionary with a real trust-anchor design. Prefer a signed artifact manifest verified using a pinned public key. Keep the private signing key outside the repository and artifact directory. Define an explicit authorized provisioning process for approving new artifact digests. Never automatically trust a digest just because training generated it.
2. Preserve fixed trusted-root authority, resolved-path containment, and hash/signature verification before joblib.load.
3. Enforce exact nested workflow-manifest schemas. Reject unknown keys, missing fields, invalid types, empty manifests, and incorrect target definitions.
4. Add direct adversarial tests for:
   - Model ID and version mismatch
   - Wrong target definitions
   - Missing model components
   - Malformed nested workflows and unknown keys
   - NaN and infinity
   - Empty, multiple, and nonnumeric predictions
   - Invalid signatures or altered manifests
5. Ensure all failures raise InferenceRejected. Preserve no-fallback behavior and separate sample_range and individual_weight workflows.
6. Update the design document with the actual trust-anchor, key-management, provisioning, and Joblib limitations. Clearly state the threat model and unresolved deployment risks.
7. Preserve datasets, historical artifacts, and the existing experimental status. Do not fabricate data, train without readiness, or modify Android, Firebase, or ESP32.

Run the complete ML test suite. Report changed files, test results, trust-anchor implementation, provisioning procedure, and unresolved limitations.