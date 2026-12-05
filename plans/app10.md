Act as a Senior Android Java Developer.

Update the branding and app naming of PrawnHub V2 with the following exact requirements.

### 1. WelcomeActivity Subtitle

Change the existing subtitle:

"Smart Aquaculture"

To:

"Prawn Farm Monitoring & Control System"

The WelcomeActivity should display:

PrawnHub
Prawn Farm Monitoring & Control System
[Get Started]

Keep the existing layout, styling, colors, typography, logo, spacing, and Get Started button behavior. Only change the subtitle text.

### 2. Android Home Screen App Name

The current application name displayed on the Android device home screen is:

"ShrimpHub"

Change it to:

"PrawnHub"

Inspect the appropriate Android resources, particularly:
- `app/src/main/res/values/strings.xml`
- `app/src/main/AndroidManifest.xml`
- Any launcher label or app-name resource references.

Ensure the launcher icon label displays "PrawnHub" after installation.

### 3. Important Restrictions

- Do not change the application package name.
- Do not rename Firebase paths, database nodes, or database fields.
- Do not change Firebase configuration or authentication.
- Do not modify ESP32 firmware or sensor functionality.
- Do not modify Dashboard, History, Growth, Settings, Reports, or other screens.
- Do not change navigation or button behavior.
- Do not redesign the WelcomeActivity.
- Do not modify any unrelated files.

### 4. Verification

After implementation:
1. Confirm WelcomeActivity displays "PrawnHub".
2. Confirm its subtitle displays "Prawn Farm Monitoring & Control System".
3. Confirm the Android launcher displays "PrawnHub" instead of "ShrimpHub".
4. Build the project and report whether it succeeds.
5. List only the files modified.

Make only these branding changes.