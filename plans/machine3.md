# PrawnHub V2 — Implement Machine Learning Now

Implement a real Random Forest Regression ML feature in the existing Android Java application.

**Deadline:** Final defense, first week of December 2026.

### 1. Inspect first
- Inspect the Android project, Firebase structure, sensor history, existing GrowthActivity and dashboard.
- Identify actual sensor field names, timestamps, sampling intervals and missing values.
- Existing Firebase history is under `/ShrimpHub/history`.
- Do not assume every record is valid or that all historical data is real.
- Exclude records marked `simulated_reconstruction` or otherwise identified as simulated.
- Never delete, overwrite or modify existing sensor history.

### 2. Build the ML training pipeline
Use Python and scikit-learn RandomForestRegressor.

Train models to forecast sensor values one hour ahead:
- Temperature
- TDS (use as a salinity proxy, not verified salinity unless calibrated)
- Turbidity
- Water level

Use previous sensor readings as input features, including appropriate lag values, rolling averages and time features.

Requirements:
- Sort records chronologically.
- Handle missing values, duplicate timestamps and irregular sampling intervals.
- Construct training labels from actual future readings.
- Prevent future-data leakage.
- Split training, validation and test data chronologically, not randomly.
- Report MAE, RMSE and R² for every prediction target.
- Compare against a simple persistence baseline (latest reading).
- Do not claim the model is useful if it performs worse than the baseline.
- Save preprocessing information and model artifacts.

### 3. Integrate with Android
Inspect the best deployment approach for the existing project. Prefer a reliable offline inference implementation using exported model artifacts and Java-compatible prediction code.

Do not require a new paid service or expose Firebase credentials.

Add a Farmer dashboard prediction section showing:
- Current sensor reading
- Predicted reading one hour ahead
- Prediction timestamp
- Model status
- Clear message when prediction is unavailable

Clearly label predicted values. Never display predictions as actual sensor readings.

### 4. Data integrity and safety
- Preserve existing Firebase paths and functionality.
- Do not fabricate training records, sensor values or model accuracy.
- Do not use sensor predictions as actual prawn weight, length or harvest predictions.
- Keep existing monitoring and control functions working.
- Do not let predicted readings automatically activate pumps, aerators or feeders.

### 5. Testing and defense preparation
- Build the Android project and run available tests.
- Verify inference using held-out historical records.
- Show actual versus predicted values and evaluation metrics.
- Document the training process, features, target variables, limitations and deployment method.
- Report all modified files, required dependencies, training commands and remaining issues.

**Important:** Implement the complete working pipeline, not just a mock prediction screen. If historical data is insufficient for a target, report that limitation instead of inventing a result.