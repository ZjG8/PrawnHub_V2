# One-hour sensor forecasts

The app forecasts environmental sensor values only: temperature, TDS, turbidity, and water level. TDS is only a salinity proxy unless the installed sensor is calibrated. Forecasts never control equipment and are not prawn growth, weight, or harvest predictions.

## Train

Export Firebase data manually, then run:

```powershell
py -m pip install -r tools/requirements-ml.txt
py tools/train_sensor_forecast.py path/to/firebase-export.json
```

The trainer excludes records marked simulated or reconstruction, sorts/deduplicates timestamps, resamples to 15-minute observations, uses prior lags/rolling means/time features, and uses chronological 60/20/20 splits. It writes per-target MAE, RMSE, R2, and the persistence-baseline MAE to `docs/sensor-forecast-metrics.json`.

Only targets with better test MAE than persistence are exported to `app/src/main/assets/sensor_forecast_model.json`. The Android app loads that artifact offline. If data is insufficient or a target loses to baseline, it remains unavailable rather than displaying a fabricated forecast.

## Current deployment

The currently packaged artifact exports temperature, TDS, and turbidity only. Water level was withheld because it did not beat the persistence baseline. The Android dashboard validates artifact format/version, horizon, interval, feature order, tree fields, and deployed targets before running inference. Artifact loading and inference run off the UI thread.

## Limits

The model needs five complete 15-minute reading slots before it can forecast. A prediction is an environmental forecast only and should be checked against actual readings.
