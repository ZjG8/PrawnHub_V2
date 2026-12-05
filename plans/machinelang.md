# PrawnHub Growth Machine Learning — Mock Defense Result

**Purpose:** Demonstrate the existing growth research pipeline using the six genuine sample-range observations supplied in the project dataset.  
**Important status:** Research-only fit. This is not a validated farm prediction and must not be used for feeding or harvest decisions.

## 1. Dataset used

The model uses six measured sample-range events, each based on five representative prawns:

| DOC | Sampling date | Observed low–high range |
|---:|---|---:|
| 0 | 2026-10-01 | 0.7–1 mg |
| 7 | 2026-10-08 | 10–15 mg |
| 14 | 2026-10-15 | 80–250 mg |
| 21 | 2026-10-22 | 0.6–0.8 g |
| 30 | 2026-10-31 | 0.8–1.0 g |
| 45 | 2026-11-15 | 1.2–1.5 g |

These are low/high endpoints among sampled prawns. They are not means, confidence intervals, or individual-animal records.

- Measurement events: **6**
- Independent culture IDs confirmed: **0**
- Legacy chronology count: **1**
- Observed DOC range: **0–45**
- Requested demonstration point: **DOC49**

## 2. Candidate model results

Two sigmoid candidate families were fitted separately to the low and high endpoints.

| Candidate fit | In-sample RMSE | Fitted asymptote |
|---|---:|---:|
| Logistic low endpoint | 0.0860 g | 1.2000 g |
| Logistic high endpoint | 0.0986 g | 1.5000 g |
| Gompertz low endpoint | 0.0672 g | 1.2407 g |
| Gompertz high endpoint | 0.0743 g | 1.5907 g |

RMSE values above are calculated on the same six observations used to fit the curves. They are **in-sample fit errors**, not independent validation errors, prediction intervals, or proof of generalization.

## 3. Exploratory DOC49 curve values

Evaluating the existing fitted equations at DOC49 gives:

| Endpoint | Logistic curve | Gompertz curve |
|---|---:|---:|
| Low endpoint | 1.185 g | 1.194 g |
| High endpoint | 1.475 g | 1.502 g |

Across the two candidate curve families, the illustrative DOC49 curve outputs are approximately:

- Low endpoint: **1.18–1.19 g**
- High endpoint: **1.47–1.50 g**

**These are exploratory mathematical extrapolations only.** DOC49 is beyond the last measured DOC45 event. The research pipeline is not prediction-ready because it has only one legacy chronology, zero confirmed independent culture IDs, and six events rather than the engineering readiness targets of at least five independent cultures and fifteen genuine events. The readiness targets are safeguards, not a guarantee of biological validity if reached.

## 4. Interpretation

The candidate curves describe a rapid increase in the observed sample-range endpoints during the early sampling period, followed by a flattening trend in the fitted curves near the latest observation. The fitted asymptotes are approximately 1.20–1.59 g, well below the project's provisional market/harvest reference bands.

This does **not** establish that the prawns will stop growing at those weights. The asymptotes are fitted parameters from a very small dataset, not biological maximum weights. Additional genuine measurements from independently identified cultures are needed to test whether the fitted shape generalizes.

## 5. Harvest evaluation

A harvest date or harvest-readiness result cannot be estimated from this evidence. There are no verified actual harvest outcome labels, no approved predictor artifact, and insufficient independent-culture validation.

The project's provisional reference bands (around 15 g for partial harvest, 20–25 g preferred marketable size, and 25–30 g final-harvest reference) are reference classifications only, not universal biological rules or actual harvest outcomes.

## 6. Mock-defense explanation

> “For the growth machine-learning component, we used six actual sampling events from DOC0 to DOC45. Each event records the minimum and maximum weights among five representative prawns. We fitted Logistic and Gompertz growth curves to examine the observed growth pattern. The fitted curves show an increasing trend that begins to flatten near the latest measurement. However, we currently have only one legacy culture chronology and no confirmed independent culture IDs, so the model is still in the research stage. We can show the mathematical curve outputs for DOC49 as an exploratory illustration, but we do not present them as validated predictions. Harvest-date prediction is also withheld because we do not yet have verified harvest outcomes.”

## 7. Recommended presentation

1. Show the six measured sample ranges first.
2. Show the attached fitted-curve chart.
3. Explain that Logistic and Gompertz are candidate curve fits.
4. If asked about DOC49, show the exploratory values in Section 3 and clearly state that they are extrapolations, not supported predictions.
5. Explain that independent culture data and actual harvest outcomes are needed before enabling validated growth and harvest predictions.

**Do not rename these DOC49 values as actual measurements, validated predictions, or harvest estimates.**
