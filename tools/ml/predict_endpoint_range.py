"""Query the isolated experimental PrawnHub endpoint-model bundle."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import joblib
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ml.endpoint_range_experiment import DEFAULT_OUTPUT, ordered_pair


def main() -> int:
    parser = argparse.ArgumentParser(description="Predict an experimental PrawnHub sample-weight range from DOC only.")
    parser.add_argument("--culture-day", required=True, type=int)
    parser.add_argument("--artifact", type=Path, default=DEFAULT_OUTPUT / "endpoint_experiment_models.joblib")
    parser.add_argument("--candidate-model", default="median_baseline", help="Experimental candidate to inspect; no candidate is validated or selected as best.")
    parser.add_argument("--allow-extrapolation", action="store_true", help="Permit DOC outside the observed range for inspection only.")
    args = parser.parse_args()
    if args.culture_day < 0:
        parser.error("--culture-day must be non-negative.")
    bundle = joblib.load(args.artifact)
    start, end = bundle["observed_doc_range"]
    if not args.allow_extrapolation and not start <= args.culture_day <= end:
        parser.error(f"DOC must be within the observed experimental range {start}–{end}; use --allow-extrapolation only for inspection.")
    candidates = bundle.get("candidate_models", {})
    if args.candidate_model not in candidates:
        parser.error("--candidate-model must be one of: " + ", ".join(sorted(candidates)))
    candidate = candidates[args.candidate_model]
    features = np.array([[args.culture_day]], dtype=float)
    low, high = ordered_pair(float(candidate["lower_model"].predict(features)[0]), float(candidate["upper_model"].predict(features)[0]))
    print(json.dumps({"status": bundle["status"], "candidate_model": args.candidate_model, "culture_day": args.culture_day, "predicted_min_weight_g": low, "predicted_max_weight_g": high, "result_semantics": "Experimental estimate of lower and upper endpoints of a five-prawn representative sample range; not average weight.", "warning": "Not validated and not for farm, feeding, or harvest decisions."}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
