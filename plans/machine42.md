Perform a READ-ONLY PrawnHub V2 System-Wide Capstone Verification.

Inspect the existing Android application, Firebase integration, ESP32 communication, Python ML tools, and project documentation.

Evaluate these modules:

1. Authentication and role-based access
2. Admin Dashboard and Farmer Dashboard
3. Growth monitoring and experimental DOC baseline predictions
4. History and Firebase historical records
5. Sensor monitoring and data freshness
6. Pump, aerator, filter, and feeder controls
7. Firebase synchronization and error handling
8. Reports and PDF/Excel exports
9. Settings and threshold configuration
10. ESP32 firmware integration and hardware pin/control consistency

For each module, report:
- PASS: supported by code and available tests.
- WARNING: implemented but needs runtime or hardware verification.
- FAIL: confirmed implementation defect.
- NOT VERIFIED: insufficient evidence.

Check navigation, data paths, permissions, null handling, stale/offline data, and consistency between Android, Firebase, and ESP32.

Do not modify files, fabricate test results, assume hardware works from source code alone, or claim Firebase/ESP32 runtime success without evidence.

Run relevant existing automated tests where practical.

Finish with:
- Overall readiness assessment.
- Critical blockers.
- Manual demonstration checklist.
- Exact files or features requiring correction.

Do not generate another implementation plan until the findings are reported.