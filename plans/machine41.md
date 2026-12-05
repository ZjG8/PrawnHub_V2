Proceed with PrawnHub V2 Growth Module Finalization.

Use the findings from the previous Growth integration review. Do not repeat the review from scratch.

1. Fix only confirmed FAIL issues and necessary WARNING issues.
2. Preserve the distinction between:
   - DOC-based experimental baseline predictions.
   - Observed sample-weight ranges.
   - Actual individual-prawn measurements.
   - Literature-based harvest references.
3. Keep experimental predictions clearly labeled. Do not claim scientific validation, whole-pond accuracy, or automatic harvest readiness.
4. Preserve existing Firebase integration and Growth page functionality.
5. Improve usability only where needed to resolve identified issues.
6. Add or update focused tests for changed behavior.
7. Run relevant Android unit tests and `assembleDebug`.
8. Report changed files, test results, build result, and unresolved limitations.

Do not fabricate data, create new ML models, modify ESP32 firmware, or expand the scope into unrelated modules.