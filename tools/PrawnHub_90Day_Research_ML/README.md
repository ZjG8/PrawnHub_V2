# PrawnHub 90-Day Research ML Demonstration

This standalone Streamlit demonstration trains a Random Forest using the published mean body weights in Kumari, Naik, and Reddy (2018), Table 1. It is research data and is **not PrawnHub farm data**.

## Run on Windows

Double-click `run_demo.bat`. It checks for Python, creates a project-local `.venv`, installs `requirements.txt` into that environment, trains the final model if the saved artifact is absent, runs the chronological holdout evaluation, and starts Streamlit at `http://localhost:8501`.

The launcher deliberately does not open an external browser automatically; Streamlit prints the local address and the user can open it in a browser.

## Reproduce training and evaluation manually

```powershell
python -m pip install -r requirements.txt
python evaluate_model.py
python train_model.py
python -m streamlit run main.py
```

Evaluation uses DOC0, 30, 45, and 60 for training (16 group means) and DOC75 and 90 for testing (8 group means). Each DOC is assigned wholly to one partition, so all four treatment groups remain together. Evaluation is run before final training; `train_model.py` then saves a final demonstration artifact trained on all 24 rows.

## Model

`RandomForestRegressor` uses three inputs: DOC, stocking density (20 or 40 pcs/m²), and probiotic treatment (No/Yes). Density and treatment are one-hot encoded; DOC remains numeric. The target is the published treatment-group mean body weight in grams. Predictions are calculated by the fitted model; no prediction values are hardcoded.

The app shows published observed points separately from its generated curve and selected prediction. When evaluating, use the holdout metrics written by `evaluate_model.py`.

## Data and limitations

`dataset.csv` contains 24 values transcribed from the original article's Table 1 at DOC0–90. `sd_g` records the paper's reported standard deviation where printed; it is not a model feature. See [research_source.md](research_source.md) for source details and transcription notes.

There are only four ponds, one per density-by-probiotic condition. This confounds treatment with pond effects. The eight holdout records are two later time points from the same four ponds, so metrics are descriptive rather than independent-culture validation. The model is not validated for farm management, feeding, harvest decisions, or causal claims about probiotics. It predicts group mean weight only, not individual prawn weights, sample ranges, pond biomass, or harvest outcomes.
