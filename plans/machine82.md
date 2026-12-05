# PrawnHub — Final Growth Estimate UI Adjustment

Modify only the existing Growth page.

## 1. Maximize Growth Estimate

Make the Growth Estimate section larger and more prominent.

Use the available screen width. Avoid small cards, excessive margins, and wasted empty space.

Display exactly:

**Growth Estimate**

**EXPERIMENTAL**

| LOW | HIGH |
|---|---|
| 1.18–1.19 g | 1.47–1.50 g |

**DAY 49**

Design requirements:
- Make both weight ranges large and easy to read.
- Display LOW and HIGH side by side.
- Give both values equal visual importance.
- Make the EXPERIMENTAL label visible but compact.
- Place DAY 49 clearly below the weight values.
- Use a clean, modern card with comfortable spacing.
- Make the estimate section visually prominent without making the rest of the page crowded.

## 2. Remove unnecessary content

Completely remove from the Growth page:
- "Estimate only. Not yet verified."
- Advanced Model Details section and its visible entry/button.
- The separate Experimental label at the top of the page.
- Repeated technical explanations and unnecessary text.

Keep only one EXPERIMENTAL label inside the Growth Estimate card.

## 3. Preserve important safeguards

The result must remain identified as experimental. Do not present it as a measured weight or validated prediction.

Do not modify the underlying model calculations, research artifacts, or prediction safeguards.

## 4. Restrictions

- Only modify the Growth page and strictly necessary UI resources.
- Do not modify other application screens.
- Do not modify Firebase data or device-control paths.
- Do not modify ESP32 firmware.
- Preserve existing working functionality.

## 5. Verification

Build the Android application, run relevant tests, inspect the Git diff, and report the changed files.

**Final desired layout:**

Growth Estimate

[ EXPERIMENTAL ]

[ LOW ]                 [ HIGH ]
1.18–1.19 g             1.47–1.50 g

              DAY 49

No additional explanation or advanced model details.