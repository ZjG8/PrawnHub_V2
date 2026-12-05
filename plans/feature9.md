Inspect and add temporary diagnostic logging to the Firebase History retrieval process in PrawnHub V2.

**Project:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

Requirements:

1. Log the Firebase authenticated user's UID, or `NULL` if no user is signed in.
2. Log the exact database path being queried.
3. Log the query parameters, including ordering and limit.
4. In `onDataChange()`, log:
   - Whether a snapshot was received.
   - `snapshot.exists()`.
   - `snapshot.getChildrenCount()`.
   - Number of records successfully parsed.
   - Number of records skipped and the reason.
5. In `onCancelled()`, log the complete Firebase error code and message.
6. Log the number of records submitted to the History adapter.
7. Do not log passwords, authentication tokens, or private credentials.

**Important restrictions:**
- Do not modify Firebase database rules.
- Do not delete, overwrite, migrate, or modify Firebase records.
- Do not modify ESP32 firmware.
- Do not change the existing History UI, filtering, pagination, or parser behavior.
- Do not refactor unrelated files.
- Preserve all existing functionality.

After implementation, build the project and report the diagnostic log tags to filter in Android Studio Logcat.