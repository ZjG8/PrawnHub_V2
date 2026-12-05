Investigate the exact source of this Growth Activity error:

"Not saved; Firebase Growth permissions must support this initial measurement."

Project: C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2

DIAGNOSTICS ONLY. Do not modify any files or Firebase rules.

1. Search the entire Android project for the exact error message and identify the Java class and method that display it.

2. Inspect the condition that triggers this message. Determine whether it is:
   - A hardcoded application restriction.
   - A Firebase permission check.
   - A database schema or supported-field check.
   - A failed Firebase write.
   - A missing initial DOC0 persistence implementation.

3. Trace the Start New Culture Confirm operation and identify the exact Firebase path and fields expected for saving:
   - New culture ID.
   - Culture start date.
   - Active culture status.
   - Initial DOC0 minimum weight.
   - Initial DOC0 maximum weight.
   - Independent units for minimum and maximum weight.
   - Optional sample count and notes.

4. Determine why the application rejects the operation for Admin and Farmer separately.

5. Compare the expected structure with the existing Growth Firebase structure, including the existing latest_measurement record.

6. Report the exact cause and minimum safe fix.

IMPORTANT:
- Do not make Firebase writes public.
- Do not remove Admin authentication.
- Do not require Farmer login.
- Do not modify Firebase rules.
- Do not modify Dashboard, History, Settings, Reports, ESP32, or other unrelated features.
- Do not implement changes. Return findings only.