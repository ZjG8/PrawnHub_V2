Inspect my PrawnHub_V2 Android project and locate the implementation responsible for System Control and Feed Control updates.

Firebase paths:
- `/ShrimpHub/control`
- `/ShrimpHub/feeder`

The app displays "Control update failed" when I operate these controls.

Tasks:
1. Search the entire Android project for the error message and all Firebase write operations.
2. Identify the exact Java classes and methods responsible for pump controls and feeder controls.
3. Trace their Firebase references, authentication state, write operations, and failure callbacks.
4. Check whether they use the correct paths and field names expected by my ESP32 code.
5. Do not modify anything yet.
6. Report the exact file names, method names, relevant code, and likely cause of the failure.

Do not change Firebase Rules or modify the Android implementation during this investigation.