Fix the remaining PrawnHub ML inference audit findings only.

Inspect the current inference implementation, tests, training metadata writer, and design document.

1. **Independent trust anchor:** Move the expected artifact SHA-256 to a separately protected trust source, such as a pinned allowlist or signed manifest verified with a trusted public key. Do not trust a hash stored only in editable sidecar metadata. Verify before `joblib.load`.
2. **Trusted root:** Remove caller-controlled `trusted_root` overrides from public inference functions. Use a fixed trusted configuration and retain resolved-path and symlink containment checks.
3. **Strict metadata:** Reject unknown keys, missing fields, invalid types, empty workflow manifests, and malformed nested target definitions.
4. **Adversarial tests:** Add tests for model ID/version mismatch, wrong targets, missing model components, malformed workflows, NaN, infinity, empty output, multiple outputs, and nonnumeric output. Assert failures raise `InferenceRejected`.
5. **Documentation:** Explain the trust-anchor design and remaining Joblib limitations accurately. Never claim arbitrary or compromised Joblib artifacts are safe.
6. Preserve no-fallback behavior, separate workflows, original datasets, and existing legacy artifacts. Do not fabricate data, train without readiness, or modify Android, Firebase, or ESP32.

Run the complete ML test suite. Report changed files, test results, trust-anchor design, and any unresolved limitations. Keep the system experimental only.