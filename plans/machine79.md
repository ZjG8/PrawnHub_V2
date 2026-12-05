# Simplify PrawnHub Growth Page — Minimal Farmer UI

Modify ONLY the existing Growth page.

## Main goal
Make the Growth page extremely simple for farmers who are not familiar with computers or technology.

Use:
- Simple English
- Very short labels
- Big numbers
- Clear charts
- Large readable text
- Minimal information
- Clean cards
- Easy-to-understand colors and status labels

## Keep only 3 sections

### 1. Latest Weight
Show:
- 1.2–1.5 g
- Day 45
- Nov 15, 2026

Use a large number.

### 2. Growth History
Show one simple line chart using the six actual measured weight ranges.

Use only these labels:
- Day
- Low
- High

### 3. Growth Estimate
Show:
- Low: 1.18–1.19 g
- High: 1.47–1.50 g
- Day 49
- Experimental badge

Add only this short warning:
"Estimate only. Not yet verified."

## Remove
- Long descriptions
- Technical paragraphs
- Repeated explanations
- Unnecessary statistics
- Multiple charts
- Excessive buttons
- Technical model details from the main screen
- Complicated machine-learning terminology

## Important
- Keep the experimental result clearly distinguished from actual measurements.
- Do not call it a verified prediction.
- Do not invent actual weights or harvest dates.
- Preserve the existing model safeguards.
- Do not change other screens, Firebase controls, ESP32 firmware, History, Admin, Login, or Reports.
- Reuse the existing chart library.
- Preserve all existing working functionality.

## Final check
Build the app and run relevant tests. Check that the Growth page can be understood quickly by a farmer without reading long explanations.

**Design principle: Big numbers. Short words. Simple charts.**