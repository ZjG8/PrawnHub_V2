Review the current PrawnHub V2 Growth page integration. Do not modify files yet.

Inspect:
- `GrowthActivity.java`
- `GrowthPredictionService.java`
- `DocGrowthBaselinePredictionService.java`
- `activity_growth.xml`
- Related tests and ML documentation.

Check:
1. Whether the DOC baseline is clearly distinguished from ML predictions.
2. Whether observed sample-weight ranges are distinguished from individual-prawn weight predictions.
3. Whether literature-based harvest references are separate from model outputs.
4. Whether unsupported DOC values, missing data, and experimental limitations are handled honestly.
5. Whether the UI makes any unsupported claims about accuracy, harvest readiness, or whole-pond growth.
6. Whether existing functionality or Firebase integration is affected.

Return a concise findings report with PASS, WARNING, or FAIL for each item. Do not change code, generate new models, or repeat completed ML experiments.