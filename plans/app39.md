# Create PrawnHub 90-Day Research ML Demonstration

## Target directory

Create the new standalone demonstration inside:

`C:\Users\sijey\OneDrive\Desktop\PrawnHub\MACHINE LEARNING`

Use this exact directory. Do not create another Desktop folder.

## Folder organization

Create the following structure:

```text
MACHINE LEARNING/
├── Original_PrawnHub_ML_Demonstration/
│   └── (Existing files must remain untouched)
│
└── PrawnHub_90Day_Research_ML/
    ├── main.py
    ├── train_model.py
    ├── evaluate_model.py
    ├── dataset.csv
    ├── requirements.txt
    ├── README.md
    ├── run_demo.bat
    ├── results.txt
    ├── research_source.md
    └── model/
        └── (Trained model artifact)
```

If the existing directory already contains files, inspect them first. Never overwrite or delete existing work.

## Demonstration objective

Build a standalone Random Forest Regression demonstration using published Litopenaeus vannamei growth data covering DOC0–90.

Use the published study:

Kumari, L. C. H., Naik, K. M., and Reddy, M. S. (2018).
"Growth Potentials of Pacific Shrimp Litopenaeus vannamei Under Different Stocking Densities with Probiotics Application."

Source:
https://www.journalajst.com/sites/default/files/issues-pdf/5736.pdf

Extract and verify all dataset values directly from the original research table. Do not assume or fabricate values from this prompt if they conflict with the source.

## Model requirements

- Use Python and scikit-learn.
- Train an actual RandomForestRegressor.
- Features: DOC, stocking density, and probiotic treatment.
- Target: published mean body weight in grams.
- Support DOC0–90.
- Include all four treatment groups.
- Save the trained model and dataset.
- Implement genuine prediction using the saved model.
- Do not hardcode predictions.
- Clearly distinguish published observations from model-generated predictions.

## Evaluation

Use chronological holdout evaluation:
- Training: DOC0, 30, 45, 60.
- Testing: DOC75 and 90.
- Keep all treatment groups for a given DOC in the same split.
- Report actual MAE, RMSE, and R² where appropriate.
- Explain the limitations of the small dataset and single-study source.

After evaluation, train the final demonstration model using the complete dataset.

## Interface

Build a simple Streamlit interface with:
- Model information and training status.
- Dataset source and observation count.
- DOC input.
- Stocking density selection.
- Probiotic treatment selection.
- Predict button.
- Actual predicted weight in grams.
- Growth curve visualization.
- Separate observed and predicted markers.
- Evaluation metrics.
- Research limitations.

## Launcher

Create `run_demo.bat` that:
1. Checks Python installation.
2. Installs required dependencies when needed.
3. Trains the model if no saved model exists.
4. Starts Streamlit.
5. Opens or displays the local browser address.

## Strict restrictions

Do not modify:
- PrawnHub Android application.
- Existing original standalone demonstration.
- Existing ML model and manifest.
- Firebase.
- ESP32 firmware.
- Existing farm records.

Do not label this research model as trained on PrawnHub farm data.

## Final verification

Run the demonstration and test:
- DOC0
- DOC30
- DOC