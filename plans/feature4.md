# PrawnHub V2 – Growth Estimate and About PrawnHub Updates

Update only the existing Growth Estimate and About PrawnHub screens.

**IMPORTANT:** Preserve the existing Android application, Firebase integration, growth calculations, and deployed ESP32 functionality. Do not redesign unrelated screens.

## 1. Growth Estimate – Restore Progress Indicator

Current display:

- Growth Estimate
- Growth progressing
- DOC49 estimate unavailable

### Required changes

Keep the following:

**Growth Estimate**

**Growth progressing**

**DOC49 estimate unavailable**

However, restore the growth progress indicator/bar that was previously displayed on the Growth page.

Requirements:
- Find the earlier implementation or existing progress component in the project history, Git history, or existing source files.
- Restore the previous progress bar design and placement as closely as possible.
- Preserve its original calculation and data source if they are still available.
- Do not remove the current Growth Estimate status or DOC49 estimate unavailable message.
- Do not fabricate a DOC49 weight prediction.
- Do not invent a progress percentage or harvest completion percentage.
- If the previous progress calculation or data source is no longer available, report this instead of creating an unsupported calculation.
- Keep the Growth page clean, readable, and consistent with the existing PrawnHub design.

The goal is to restore the previous visual progress indicator, not to introduce a new prediction model.

## 2. About PrawnHub – Update Project Information

Update the existing About PrawnHub screen.

Replace the current description:

"Smart Monitoring and Control System for Indoor Prawn Farming"

With the following exact project title:

**PrawnHub: An IoT-Based and Machine Learning Control System for Indoor Prawn Farming**

### Required About screen content

**PrawnHub**

**Version 1.0**

**PrawnHub: An IoT-Based and Machine Learning Control System for Indoor Prawn Farming**

**Developed By**
- Zj Gilbuena
- Mikko Garduna
- Jovin Barretto
- Franz Velasco

**School**

Polytechnic University of the Philippines  
Lopez, Quezon Branch

**Technologies Used**
- ESP32
- Firebase
- Android Studio

### Design requirements
- Retain the existing About screen layout and styling where possible.
- Display the project title clearly.
- Use readable spacing between sections.
- Keep developer names and school information properly aligned.
- Display the technologies as a simple list.
- Preserve the existing PrawnHub logo if it is already displayed.
- Do not add unrequested technologies or developer information.

## 3. Preservation and Testing

Before editing:
- Inspect the existing Growth and About screen implementations.
- Locate the previous Growth progress indicator implementation if available.
- Check Git status and preserve all user changes.

After editing:
- Verify that the Growth progress indicator is restored.
- Verify that the DOC49 estimate remains unavailable unless a valid estimate already exists.
- Verify that all About PrawnHub text matches the requested content.
- Verify that existing Growth calculations and Firebase data remain unchanged.
- Run the Android build and available tests.

### Strict restrictions
- Do not modify ESP32 firmware.
- Do not restructure Firebase.
- Do not change growth model calculations.
- Do not fabricate growth progress or predicted weight.
- Do not modify unrelated screens or features.

Only implement the changes specified in this prompt.