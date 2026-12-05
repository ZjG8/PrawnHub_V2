# PrawnHub V2 – Controlled Implementation and Feature Integration

You are working on my existing Android Studio project:

**Project:** PrawnHub V2  
**Project path:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`  
**Package:** `com.example.prawnhub_v2`  
**Firebase project:** `prawnhub-a5eca`

Your task is to implement the requested improvements in the existing PrawnHub V2 application.

This is an enhancement of an existing application, NOT a new application or a complete redesign.

# 1. MOST IMPORTANT: PRESERVE THE EXISTING SYSTEM

The current Android application already contains working features, and the ESP32 is deployed at the actual farm and has collected sensor data.

You MUST follow these rules:

### Android application preservation
- Preserve the existing Android project structure and architecture.
- Do not rebuild the application from scratch.
- Do not replace existing activities, layouts, or working implementations unnecessarily.
- Do not remove existing features.
- Do not modify existing sensor monitoring calculations.
- Do not break the Dashboard, History, Growth, Settings, Admin Dashboard, Reports, or other existing screens.
- Preserve existing navigation and functionality unless a change is explicitly required and approved.
- Preserve existing Firebase integration and data formats.
- Preserve existing authentication and session behavior wherever possible.
- Do not change existing Gradle or dependency versions unnecessarily.

### ESP32 preservation
- DO NOT modify the Arduino or ESP32 firmware.
- DO NOT change the ESP32 source code.
- DO NOT change GPIO pins, sensors, relays, pumps, feeder hardware, or sensor calculations.
- DO NOT change the existing ESP32 Firebase paths or command formats.
- DO NOT require reflashing or redeploying the ESP32.
- DO NOT introduce changes that require the deployed ESP32 to use a new Firebase structure.

The existing ESP32 must continue working exactly as it does now.

### Firebase data preservation
- Do not delete existing Firebase records.
- Do not overwrite existing sensor history.
- Do not rename or restructure existing Firebase nodes.
- Do not change the existing Firebase database URL or region.
- Add only the minimum necessary Firebase data for new features.
- Maintain backward compatibility with the deployed ESP32.

# 2. LOGIN, ACCOUNT CREATION, AND ROLE SELECTION

Implement the requested authentication and navigation flow while preserving existing user access and permissions.

Desired navigation:

Welcome Screen → Get Started → Login / Create Account → Role Selection → Appropriate Dashboard

Requirements:

- Keep the existing PrawnHub Welcome screen design where possible.
- Add a Login screen before Role Selection.
- Add account creation functionality.
- Preserve the existing Admin and Farmer roles.
- Admin users must access the Admin Dashboard.
- Farmer users must access the Farmer Dashboard.
- Prevent unauthorized users from accessing Admin features.
- Verify user roles and account status through Firebase, not merely through the selected role on the screen.
- Preserve existing SessionStore and authentication behavior where possible.
- Handle logout, session restoration, and invalid accounts correctly.

IMPORTANT ACCOUNT RULES:

The existing intended account model must be respected:
- Admin accounts can be created through the authorized admin account creation process.
- Admin users can manage farmer profiles.
- Do not introduce unrestricted public Admin registration.
- Do not automatically grant Admin privileges to newly registered users.
- Existing Farmer access must remain supported.
- Do not require farmers to create email/password accounts if the existing farmer access model does not use them.

If the requested Login-before-Role-Selection flow conflicts with the existing Farmer access model, implement a secure compatible flow and explain the necessary adjustment rather than breaking farmer access.

# 3. EMERGENCY BUTTON – MAKE IT FUNCTIONAL

Inspect the existing Emergency Button and its current implementation.

Requirements:
- Make the button functional using the existing Firebase communication structure.
- Identify the existing pump, aerator, filter, and feeder control commands.
- Use only commands that the deployed ESP32 already supports.
- Add a confirmation dialog before executing critical actions.
- Display the actual command and operation status.
- Provide clear success, failure, and connection error messages.
- Prevent duplicate command submissions.
- Handle ESP32 offline conditions.
- Keep the Emergency Button accessible to the appropriate Admin and Farmer users.
- Preserve existing manual controls.

IMPORTANT SAFETY REQUIREMENTS:
- Do not assume that sending a Firebase command means the physical equipment successfully operated.
- Distinguish between command submitted, ESP32 acknowledgment, and confirmed physical operation.
- Do not automatically turn off essential aeration without an existing safe and supported emergency procedure.
- Never invent an acknowledgment or operation status.

If the current ESP32 firmware does not support a requested emergency action, do not modify the firmware. Explain the limitation and implement only the supported actions.

# 4. NOTIFICATION SYSTEM

Implement notifications without changing ESP32 firmware.

First inspect the existing Firebase data and identify available alert conditions.

Requirements:
- Notify users about important supported farm monitoring events.
- Include sensor readings and timestamps when available.
- Provide understandable notification titles and descriptions.
- Avoid repeatedly sending the same alert.
- Handle notification permissions on supported Android versions.
- Support notifications when the app is in the background, if the existing Firebase/backend configuration permits it.
- Preserve the current sensor monitoring functionality.

Inspect whether Firebase Cloud Messaging is already configured.

If a backend or Cloud Functions implementation is required:
- Explain the additional setup.
- Do not expose Firebase service account credentials in the Android application.
- Do not place private server credentials in the Android source code.
- Do not claim notifications work in the background until the necessary backend and FCM configuration has been tested.

# 5. AUTOMATIC FEEDING AND MANUAL FEEDING

Make the existing feeding functionality usable through the Android application.

Inspect the existing:
- Firebase feeder nodes.
- Manual feeding commands.
- Automatic feeding settings.
- ESP32 RTC schedule implementation.
- Feeding logs and status fields.

Requirements:
- Preserve the existing feeder command format.
- Provide Manual Feed functionality.
- Provide automatic feeding enable/pause controls if supported.
- Allow the farmer to view the configured feeding schedule.
- Display feeding status and available feeding logs.
- Prevent duplicate commands.
- Handle offline and failed command conditions.
- Use existing ESP32-supported automatic feeding functionality.

Current intended feeding configuration:
- 30 grams per feeding.
- 4 feedings per day.
- Approximately 4 hours apart.
- 120 grams total per day.

Do not assume motor steps equal grams without calibration.

CRITICAL:
Automatic feeding must continue to execute through the deployed ESP32 and its existing RTC/schedule functionality, even when the Android application is closed.

Do not implement phone-dependent scheduling as a replacement for ESP32 automatic feeding.

If the deployed firmware does not currently support the requested schedule, report this limitation. Do not modify the firmware or falsely claim automatic feeding works.

# 6. PRAWHUB LOGO AND ANDROID APP ICON

Use the exact PrawnHub logo image previously provided by the user.

Requirements:
- Use the original logo, not a redesigned or AI-generated replacement.
- Add it as the Android launcher icon.
- Generate the required adaptive icon resources.
- Ensure the icon looks correct on different Android launchers.
- Preserve or appropriately update the Welcome screen logo.
- Do not replace the logo with the default Android icon.
- Do not modify unrelated visual elements.

If the original logo image is not accessible in the local project or workspace, ask for the file. Do not substitute another logo.

# 7. APK GENERATION

After implementation and testing:

- Run the Android build.
- Run available unit tests.
- Fix errors caused by the approved changes.
- Verify the application launches.
- Verify the login and role navigation.
- Verify the existing Admin and Farmer screens.
- Verify existing Firebase sensor data remains accessible.
- Verify the new features as far as the deployed ESP32 and Firebase configuration allow.
- Generate an installable Debug APK.
- Provide the exact APK output path.

Expected debug APK location:

`app\build\outputs\apk\debug\app-debug.apk`

If a signed release APK is required, explain the signing process and do not invent or expose keystore passwords.

# 8. IMPLEMENTATION STRATEGY

Work incrementally.

### Step 1 – Inspect
Inspect the existing project, authentication, Firebase integration, emergency controls, feeding functionality, notifications, and logo resources.

Check Git status and preserve all uncommitted changes.

### Step 2 – Establish baseline
Run the existing build and tests before modifying anything.

Record any pre-existing errors separately from errors introduced by your changes.

### Step 3 – Prepare implementation
Identify the exact files that need changes for each requested feature.

Prefer adding isolated files and functions instead of rewriting existing implementations.

### Step 4 – Implement
Implement the features one at a time:

1. Login and account creation.
2. Role selection and secure navigation.
3. Emergency Button.
4. Notifications.
5. Manual and automatic feeding integration.
6. PrawnHub launcher icon and logo.
7. APK generation.

Build and test after each major feature.

### Step 5 – Regression testing
Verify that all previously working features remain functional.

Do not proceed past a serious regression without resolving it.

# 9. STRICTLY PROHIBITED ACTIONS

Never perform these actions without explicit user approval:

- Modify Arduino or ESP32 firmware.
- Change the deployed ESP32 Firebase communication protocol.
- Delete or migrate existing Firebase sensor data.
- Rewrite the entire Android application.
- Replace existing working activities or major architecture.
- Remove existing application features.
- Change unrelated UI screens.
- Replace actual sensor readings with dummy or simulated readings.
- Fabricate feeding success, emergency operation success, or notification delivery.
- Perform destructive Git operations.

# 10. FINAL COMPLETION REPORT

When finished, provide:

1. Features successfully implemented.
2. Features that could not be completed and why.
3. Files added.
4. Files modified.
5. Existing features verified.
6. Firebase configuration or backend setup still required.
7. Confirmation that ESP32 firmware was not modified.
8. Build and test results.
9. Exact location of the generated APK.

The final goal is to improve the existing PrawnHub V2 application without sacrificing any of its current working functionality.

**Preserve first. Enhance second. Never modify the deployed ESP32.**