# PrawnHub V2 – Dashboard UI Update

Update the existing Farmer/Admin Dashboard according to the requirements below.

**CRITICAL: Preserve the existing Android application and deployed ESP32 integration. Do not rewrite the dashboard or replace working functions.**

## 1. Remove One-Hour Water Forecast

Completely remove the following Dashboard section:

- ONE-HOUR WATER FORECAST
- Model status
- Predicted sensor values
- Prediction time

Requirements:
- Remove the section from the Dashboard UI.
- Remove its unused layout space and unnecessary margins.
- Do not delete the underlying ML model, Firebase data, or prediction implementation.
- Do not modify the Growth page or other ML functionality.
- Do not affect actual sensor monitoring.

## 2. Keep Pond Status

Retain the POND STATUS section near the top of the Dashboard.

Display the existing pond condition:
- Healthy
- Monitor conditions
- Action needed

Preserve the existing condition calculation and thresholds. Do not invent new readings or change the current logic.

## 3. Sensor Monitoring Cards

Keep the existing four sensor cards in a 2-column layout:

**Temperature**
- Reading (°C)
- Condition

**Salinity**
- Reading (ppt)
- Condition

**Turbidity**
- Reading (NTU)
- Condition

**Water Level**
- Reading (ft)
- Condition

Requirements:
- Preserve real-time Firebase sensor readings.
- Keep existing sensor calculations and condition logic.
- Maintain readable values and consistent card sizes.
- Use simple labels suitable for farmers.

## 4. System Controls – Rename Labels

Keep the existing SYSTEM CONTROLS section and its four switches.

Change only the displayed labels to:

| New label | Existing function |
|---|---|
| Filter | Existing filter control |
| Salt Water | Existing salt water pump control |
| Fresh Water | Existing fresh water pump control |
| Drain Water | Existing drain water pump control |

Important:
- Change the UI labels only.
- Do not rename Firebase nodes or change command values.
- Do not change GPIO assignments or ESP32 firmware.
- Each switch must continue controlling its original equipment.
- Preserve current confirmation and connection handling.

## 5. Feed Control

Keep the existing FEED CONTROL section.

Preserve the following:
- Feeder command status.
- ESP32 schedule state, time, and interval.
- Last feed.
- Feed amount in device steps.
- Feed count.
- FEED NOW button.

Do not change the existing feeder command structure or automatic feeding implementation.

Ensure all displayed statuses reflect actual available Firebase/device data.

## 6. Move Emergency Controls to Settings

Remove the EMERGENCY CONTROLS section from the Dashboard.

Specifically:
- Remove the emergency action status from the Dashboard.
- Remove the EMERGENCY ACTION button from the Dashboard.

Move the existing Emergency Controls functionality into the existing Settings screen.

In Settings:
- Add a clearly visible section titled **EMERGENCY CONTROLS**.
- Preserve the existing emergency action implementation and supported Firebase commands.
- Provide the necessary confirmation before executing critical actions.
- Show the actual operation or command status.
- Handle offline and failed command conditions.
- Do not invent successful operation acknowledgments.
- Do not disable essential aeration without a safe, supported procedure.

Do not duplicate the emergency implementation or create a second independent command system. Reuse the existing functions and logic wherever possible.

The Emergency Controls section must be accessible to both Admin and Farmer users, subject to their existing permissions.

## 7. Admin Tools

Keep ADMIN TOOLS visible only to Admin users.

Preserve:
- User summary.
- Sensor/settings preview.
- Manage Users.
- Export Report.

Do not remove existing Admin functionality.

## 8. Bottom Navigation

Preserve the existing bottom navigation:

- Dashboard
- History
- Growth
- Settings

Ensure that moving Emergency Controls into Settings does not break navigation or existing Settings functionality.

## 9. Visual and Functional Requirements

- Follow the existing PrawnHub design system.
- Maintain consistent spacing, card styling, typography, and colors.
- Make the Dashboard farmer-friendly.
- Keep sensor readings prominent and easy to understand.
- Avoid unnecessary new UI elements.
- Ensure the Dashboard scrolls correctly on different screen sizes.
- Do not redesign unrelated screens.

## 10. Strict Preservation and Testing

Before editing:
1. Inspect the current Dashboard and Settings implementations.
2. Identify the existing emergency control functions and Firebase paths.
3. Identify the existing control-label-to-command mapping.
4. Check Git status and preserve user changes.

After editing:
1. Verify the forecast section is removed from the Dashboard.
2. Verify all four sensor cards still receive real Firebase data.
3. Verify all four system switches still control their original equipment.
4. Verify Feed Now and existing ESP32 schedule information remain functional.
5. Verify Emergency Controls are available in Settings for both authorized roles.
6. Verify Admin Tools remain Admin-only.
7. Verify History, Growth, and Settings navigation.
8. Run the Android build and available tests.

**DO NOT modify ESP32 firmware, Firebase database structure, existing sensor calculations, or unrelated application features.**

Only implement the changes requested in this prompt.