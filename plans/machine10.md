We are beginning the next ML development phase of PrawnHub V2.

PROJECT:
C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2

OBJECTIVE:
Prepare the existing project for a proper Random Forest Regression model for prawn growth prediction.

IMPORTANT:
This is DATASET AND MODEL AUDITING ONLY. Do not train a replacement model or modify the Android application yet.

Inspect:

1. Existing growth dataset CSV files in tools/data.
2. Existing Python training scripts.
3. Existing model evaluation scripts and reports.
4. Existing Random Forest or Linear Regression implementations.
5. Existing Firebase history export or prepared dataset references.
6. Existing Android growth prediction integration.

AUDIT REQUIREMENTS:

A. Dataset
- Identify the exact dataset currently used.
- Report the number of records and unique culture days.
- Identify missing values, duplicate records, and invalid values.
- Identify the target variable and its source.
- Determine whether target weights are actual measurements, estimated values, or literature-based midpoints.

B. Features
Evaluate:
- DOC
- Temperature
- Salinity/TDS
- Turbidity

IMPORTANT DATA QUALITY RULE:
The firmware used during October–November generated randomized TDS and turbidity values. Do not classify these historical values as actual sensor measurements or recommend them as valid model inputs.

Temperature was physically measured. DOC can be derived from the culture start date.

C. Target
Determine whether actual measured prawn weights are available.

Do not use:
- Existing model predictions as actual targets.
- Literature-based reference midpoints as actual measurements.
- Estimated weights as ground-truth labels.

D. Model readiness
Determine whether the available dataset supports:
- Random Forest Regression
- Linear Regression baseline
- A fair comparison between the models
- Reliable validation using data not used for training

E. Report
Create a report named:

`tools/data/prawnhub_ml_readiness_audit.md`

Include:
- Dataset inventory
- Data quality findings
- Valid and invalid features
- Target variable assessment
- Model readiness
- Recommended next steps
- Limitations

STRICT RULES:
- Do not modify Firebase data.
- Do not modify ESP32 firmware.
- Do not modify Android Java or XML files.
- Do not delete or overwrite existing datasets.
- Do not claim the model is accurate without sufficient independent validation.

After the audit, summarize the findings in the terminal and identify exactly what is needed before training.