Perform a **READ-ONLY ESP32/Firebase security compatibility audit** for PrawnHub V2.

Inspect the actual ESP32 firmware used by the farm (search project files for firmware sources; if unavailable, report that). Trace:
- Firebase authentication method and credentials used.
- Every RTDB path read, written, or updated.
- Sensor/history publishing, pump commands, feeder commands, and schedules.
- Write frequency, payload structure, timestamps, and multi-path updates.
- Whether device credentials are exposed or shared with Android users.
- Whether the firmware can support a separate, restricted device identity.

Compare findings with `tools/data/firebase_auth_security_implementation_plan.md`.

**Do not modify code, Firebase, rules, credentials, or firmware.**

Create `tools/data/esp32_firebase_security_audit.md` containing:
1. Confirmed firmware authentication method.
2. Complete RTDB read/write path and payload inventory.
3. Device security weaknesses.
4. Compatibility requirements for the proposed custom-claims user architecture.
5. Recommended secure device-authentication options and trade-offs.
6. Exact changes that would eventually be required.
7. Unknowns and decisions requiring owner confirmation.

Clearly separate confirmed findings, recommendations, and unknowns. Do not invent missing firmware behavior.