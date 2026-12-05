# PrawnHub Growth Model Demonstration

This small Windows console app loads the existing packaged growth model using the same `VerifiedEndpointRangeModel` Java source used by the Android project. It does not train or alter the model.

## Run

From this folder, double-click `run_demo.bat`, or run it in Command Prompt. A JDK with `javac` and `java` on `PATH` is required. Enter a whole-number DOC from 0 through 45. Enter `r 30` to run DOC30 twice and display whether the results match. Enter `q` to exit.

The demo compiles the existing model evaluator and `Main.java` into this folder's generated `build` directory. It loads the local copies of the model manifest and TSV from `assets`.

## How inference works

The model has two independent Random Forest regressors: one for the sample range's lower endpoint and one for the upper endpoint. Each contains 300 decision trees. A DOC value follows each tree's split conditions; the evaluator averages the trees' leaf outputs for each endpoint and applies the exponential inverse transform to return grams. The model artifact specifies a natural-log target transform and natural-exponential inverse.

This output is an estimated low/high endpoint range for a representative sample. It is not a prediction of each individual prawn, the pond population's bounds, mean weight, biomass, or harvest date.

## Validation and limitations

- The evaluator checks pinned manifest and artifact SHA-256 values, model identity, schema, tree structure, and DOC domain before inference.
- Supported input is DOC 0–45. Other values are rejected; the demo does not extrapolate.
- Repeating an input demonstrates deterministic inference for the packaged artifact.
- The manifest reports only six training observations from one culture chronology. The model is experimental and not validated for farm, feeding, or harvest decisions.
- Successful loading and repeatable predictions demonstrate software execution, not scientific validity or generalization.
- `results.txt` contains outputs captured from actual runs of the evaluator. Reference values in documentation are not used by the program.
