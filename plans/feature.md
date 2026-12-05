# PrawnHub V2 – Safe Project Inspection and Improvement Plan

Project:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

Package:
`com.example.prawnhub_v2`

## MOST IMPORTANT: PRESERVE THE EXISTING APPLICATION

The current PrawnHub application already has working Android screens, navigation, Firebase integration, authentication, sensor monitoring, pump controls, feeding functions, growth features, and ESP32 communication.

Your first responsibility is to protect these existing functions.

### Strict rules

1. Do not remove, rename, relocate, or replace existing activities, functions, methods, classes, or navigation routes.
2. Do not redesign existing screens unless a specific change is explicitly approved.
3. Do not replace existing implementations with new implementations.
4. Do not modify Firebase database paths or migrate existing data.
5. Do not modify ESP32 firmware.
6. Do not change existing sensor calculations or ML calculations.
7. Do not modify existing weight records.
8. Do not change authentication, Admin permissions, or Farmer access.
9. Do not delete files or dependencies.
10. Do not run destructive Git commands such as reset, clean, or restore.
11. Do not automatically implement all proposed features.
12. Do not make unrelated code refactoring changes.

If a proposed feature requires modifying an existing function, explain why and request approval before making that modification.

## STEP 1 – INSPECT ONLY

Do not modify any files during this step.

Inspect:

- Android activities and navigation.
- Existing XML layouts.
- Firebase integration and database paths.
- ESP32 communication.
- Manual feeding implementation.
- Automatic feeding implementation.
- Pump control implementation.
- Settings and user permissions.
- Notification implementation, if any.
- Existing launcher icon and Welcome page logo.
- Gradle configuration and build status.

Identify which requested features already exist and which are missing or incomplete.

Check Git status before doing anything. Do not overwrite or discard existing user changes.

Run a baseline build and relevant tests if possible without changing project files.

## STEP 2 – PROVIDE AN IMPLEMENTATION REPORT

Report:

1. Existing working features.
2. Existing incomplete features.
3. Missing features.
4. Files that would need modification for each proposed improvement.
5. Possible conflicts with existing functionality.
6. Firebase changes that may be required.
7. ESP32 firmware changes that may be required.
8. Baseline build and test results.

Do not implement anything yet.

STOP and wait for explicit approval.

## STEP 3 – APPROVED IMPLEMENTATION ONLY

After approval, implement only the specific feature authorized by the user.

Use these proposed priorities:

1. PrawnHub launcher icon using the supplied logo.
2. Improve and verify existing manual feeding.
3. Improve and verify existing automatic feeding.
4. Add Emergency Control inside Settings for Admin and Farmer.
5. Add notifications for feeding, equipment failures, and water-condition warnings.
6. Plan future multi-pond support.
7. Plan secure additional administrator account creation.

Complete one feature at a time.

Before modifying a file, explain why it needs to change and what existing functionality may be affected.

After each approved feature:

- Build the Android application.
- Run relevant tests.
- Check existing navigation.
- Verify existing Firebase integration.
- Report modified files.
- Report any regression or unresolved issue.

Do not proceed to the next feature without approval.

## LOGO REQUIREMENTS

Use the exact PrawnHub logo image supplied by the user.

- Do not substitute another image.
- Do not redesign the logo.
- Do not change its colors or recognizable appearance.
- Use it for the Android launcher icon.
- Preserve the existing Welcome page logo.
- Generate appropriate Android launcher and adaptive icon resources.
- Do not modify unrelated branding or layouts.

If the supplied image is not accessible in the local project workspace, ask the user to provide its local project path. Do not select another logo.

## FINAL RULE

Protect the existing PrawnHub application first.

The objective is to ADD approved functionality, not replace, relocate, or break existing functionality.

If any implementation requires a risky architectural change, stop and explain the risk before proceeding.