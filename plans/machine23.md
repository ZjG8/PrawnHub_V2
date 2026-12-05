Review and improve the existing experimental PrawnHub ML implementation only.

Files:
- `tools/ml/endpoint_range_experiment.py`
- `tools/ml/predict_endpoint_range.py`
- `tools/ml/test_endpoint_range_experiment.py`

Requirements:
1. Do not automatically declare Random Forest the best model based on the same LOO scores used to evaluate it.
2. Report LOO and chronological results separately. Explain that LOO is not a reliable time-series validation method here.
3. Keep the median baseline as a reference and clearly show how each candidate compares against it.
4. Add tests for invalid inputs, DOC boundary restrictions, prediction ordering, and experimental artifact status.
5. Ensure the prediction output clearly identifies its result as an experimental estimate of five-prawn sample-range endpoints, not average weight.
6. Do not fabricate observations, add synthetic data, use RRL values as training labels, or introduce unverified sensor features.
7. Preserve the original six observations and all existing source data.
8. Do not modify Android, Firebase, or ESP32 code.

Update the experiment report with the findings and limitations. Run the tests and report their actual results.

Do not claim that the model is validated or accurate.