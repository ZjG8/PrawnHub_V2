Update the PrawnHub V2 Growth Activity weight input forms.

### STRICT SCOPE
Modify ONLY Growth Activity-related input forms and their necessary validation and conversion logic.

Do not modify any other application screen, navigation, authentication, Firebase rules, ESP32 functionality, or unrelated features.

### 1. Separate Weight Unit Dropdowns

Currently, the initial weight form uses one shared Weight Unit selection.

Replace it with two independent unit dropdowns:

MINIMUM WEIGHT
- Decimal input field.
- Independent unit dropdown with:
  - mg
  - g

MAXIMUM WEIGHT
- Decimal input field.
- Independent unit dropdown with:
  - mg
  - g

Example:

Minimum Weight: [800.00] [mg ▼]
Maximum Weight: [1.20] [g ▼]

The user must be able to select each unit independently.

### 2. Apply to Both Weight Entry Forms

Implement the separate unit dropdowns in:

A. Initial Prawn Weight form during Start New Culture.

B. Existing Add Prawn Weight form, if its current layout and data model can safely support separate units.

Keep the existing DOC, measurement date, sample count, notes, Cancel, Save, Review, and Confirm fields and behavior.

### 3. Weight Validation and Conversion

Although the user can select different units, compare the two weights using a common internal unit.

Convert both values to grams for comparison and storage calculations:

- 1 g = 1,000 mg
- mg to g: divide by 1,000
- g to g: retain the value

Examples:
- 800 mg and 1.2 g = 0.8 g to 1.2 g (valid).
- 1.5 g and 800 mg = 1.5 g to 0.8 g (invalid).
- 500 mg and 0.4 g = 0.5 g to 0.4 g (invalid).

Validation:
- Both values must be finite and greater than zero.
- Converted maximum weight must be greater than or equal to converted minimum weight.
- Reject invalid numeric values.
- Preserve the original entered values and selected units for display if supported by the existing data model.
- Use normalized grams consistently for calculations and comparisons.
- Do not silently change the user's selected unit.

### 4. Review and Confirmation

Show each endpoint with its own selected unit in the confirmation summary.

Example:

Initial Weight Range:
800 mg – 1.20 g

Do not display a shared unit for the entire range.

### 5. Data Preservation

- Preserve existing farm measurement records.
- Do not overwrite bundled verified growth measurements.
- Do not delete previous culture records.
- Do not change the existing Firebase schema or security rules merely to support this UI change.
- If the current storage model cannot preserve separate units, explain the limitation before changing the data model.

### 6. Verification

Test:
1. Minimum mg / Maximum g.
2. Minimum g / Maximum mg.
3. Both endpoints in mg.
4. Both endpoints in g.
5. Valid and invalid converted ranges.
6. Confirmation summary displays each unit correctly.
7. Existing Add Prawn Weight validation remains functional.

Report all modified files.

IMPORTANT: Only implement this separate-unit input feature within Growth Activity. Do not modify other parts of PrawnHub V2.