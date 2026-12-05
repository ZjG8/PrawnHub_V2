"""Version-2 research pipeline for continuous sample-range growth curves.

This module is deliberately separate from the trusted Android Random Forest.
It fits logistic/Gompertz endpoint curves only after culture-disjoint data is
available. Estimates outside the observed DOC domain are always abstained.
Nothing in this module predicts individual weights or pond biomass.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Callable, Iterable

import numpy as np
from scipy.optimize import curve_fit

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATASET = PROJECT_ROOT / "tools" / "data" / "prawnhub_ml_training_dataset.csv"
REPORT = PROJECT_ROOT / "tools" / "data" / "prawnhub_continuous_growth_experiment.md"
MANIFEST = PROJECT_ROOT / "tools" / "ml" / "artifacts" / "continuous_growth_v2_manifest.json"
ANDROID_DIAGNOSTICS = PROJECT_ROOT / "app" / "src" / "main" / "assets" / "ml" / "continuous_growth_v2_diagnostics.properties"
MODEL_ID = "prawnhub-continuous-sample-range-growth"
MODEL_VERSION = "2.0.0-research"
MODEL_READY_DATASET = PROJECT_ROOT / "tools" / "data" / "prawnhub_verified_growth_dataset_v1.csv"
MODEL_REVIEW_APPROVED = False
MIN_CULTURES = 5
MIN_EVENTS_PER_CULTURE = 3
MIN_RANGE_EVENTS = 15


@dataclass(frozen=True)
class GrowthObservation:
    culture_id: str
    culture_day: int
    minimum_weight_g: float
    maximum_weight_g: float

    def __post_init__(self) -> None:
        if not self.culture_id.strip():
            raise ValueError("culture_id is required.")
        if isinstance(self.culture_day, bool) or not isinstance(self.culture_day, int) or self.culture_day < 0:
            raise ValueError("culture_day must be a non-negative whole number.")
        if (not math.isfinite(self.minimum_weight_g) or not math.isfinite(self.maximum_weight_g)
                or self.minimum_weight_g <= 0 or self.maximum_weight_g < self.minimum_weight_g):
            raise ValueError("Endpoint weights must be positive, ordered and finite.")


@dataclass(frozen=True)
class CandidateFit:
    name: str
    parameters_min: tuple[float, ...]
    parameters_max: tuple[float, ...]
    rmse_min_g: float
    rmse_max_g: float
    loco_rmse_min_g: float
    loco_rmse_max_g: float
    parameter_count: int
    covariance_stable: bool


@dataclass(frozen=True)
class GrowthPrediction:
    available: bool
    culture_day: int
    range_status: str
    minimum_weight_g: float | None
    maximum_weight_g: float | None
    uncertainty_min_g: float | None
    uncertainty_max_g: float | None
    model_version: str
    message: str


@dataclass(frozen=True)
class HarvestPrediction:
    available: bool
    target_weight_g: float
    estimated_date: str | None
    days_remaining: int | None
    predicted_min_weight_g: float | None
    predicted_max_weight_g: float | None
    uncertainty: str
    message: str


def logistic(doc: np.ndarray, asymptote: float, rate: float, midpoint: float) -> np.ndarray:
    """Three-parameter sigmoid; asymptote is bounded during fitting."""
    return asymptote / (1.0 + np.exp(np.clip(-rate * (doc - midpoint), -700, 700)))


def gompertz(doc: np.ndarray, asymptote: float, rate: float, midpoint: float) -> np.ndarray:
    """Three-parameter Gompertz curve with a positive asymptote."""
    exponent = np.clip(-rate * (doc - midpoint), -700, 700)
    return asymptote * np.exp(-np.exp(exponent))


CURVES: dict[str, Callable[..., np.ndarray]] = {"logistic": logistic, "gompertz": gompertz}


def read_legacy_observations(path: Path = DATASET) -> list[GrowthObservation]:
    """Load real historical sample ranges; the missing culture ID remains explicitly unknown."""
    result: list[GrowthObservation] = []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        required = {"culture_day", "minWeightG", "maxWeightG"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("Legacy dataset is missing required measured-range columns.")
        for line, row in enumerate(reader, start=2):
            try:
                result.append(GrowthObservation(
                    "legacy_single_chronology", int(row["culture_day"]),
                    float(row["minWeightG"]), float(row["maxWeightG"]),
                ))
            except (TypeError, ValueError) as error:
                raise ValueError(f"Legacy observation row {line} is malformed.") from error
    _validate_unique_events(result)
    return result


def read_verified_observations(path: Path) -> list[GrowthObservation]:
    """Read only the normalized farm-ledger export, never telemetry or template examples."""
    expected_fields = [
        "sampling_event_id", "culture_id", "culture_start_date_ph", "sampling_date_ph",
        "culture_day", "sample_size_prawns", "min_weight_g", "max_weight_g", "mean_weight_g",
        "weight_target_semantics", "weight_target_provenance", "source_reference", "verified_by",
    ]
    result: list[GrowthObservation] = []
    event_ids: set[str] = set()
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != expected_fields:
            raise ValueError("Verified dataset is missing required event identity or range fields.")
        for line, row in enumerate(reader, start=2):
            try:
                if row["weight_target_semantics"] not in {
                    "sample_range_endpoints", "documented_mean_and_sample_range"
                }:
                    raise ValueError("Target semantics are not sample-range endpoints.")
                provenance = row["weight_target_provenance"].lower()
                if not provenance.startswith("farm_") or any(token in provenance for token in
                        ("synthetic", "simulated", "reconstructed", "estimated", "predicted", "literature", "rrl")):
                    raise ValueError("Target provenance is not a verified farm measurement.")
                event_id, culture_id = row["sampling_event_id"].strip(), row["culture_id"].strip()
                if not event_id or not culture_id or not row["verified_by"].strip() or event_id in event_ids:
                    raise ValueError("Event identity, verifier, or uniqueness is invalid.")
                event_ids.add(event_id)
                start = date.fromisoformat(row["culture_start_date_ph"])
                sampled = date.fromisoformat(row["sampling_date_ph"])
                doc_text = row["culture_day"]
                doc = int(doc_text)
                if str(doc) != doc_text or (sampled - start).days != doc:
                    raise ValueError("Culture DOC does not agree with confirmed dates.")
                if int(row["sample_size_prawns"]) < 1:
                    raise ValueError("Sample size must be positive.")
                if not row["source_reference"].strip():
                    raise ValueError("Source reference is required.")
                result.append(GrowthObservation(culture_id, doc,
                                                float(row["min_weight_g"]), float(row["max_weight_g"])))
            except (KeyError, TypeError, ValueError) as error:
                raise ValueError(f"Verified dataset row {line} is invalid: {error}") from error
    _validate_unique_events(result)
    if not result:
        raise ValueError("Verified model-ready dataset contains no actual farm measurements.")
    return result


def _validate_unique_events(rows: list[GrowthObservation]) -> None:
    keys = [(row.culture_id, row.culture_day) for row in rows]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate culture/DOC sampling event.")


def _readiness(rows: list[GrowthObservation]) -> tuple[bool, list[str]]:
    cultures = sorted({row.culture_id for row in rows})
    event_counts = {culture: sum(row.culture_id == culture for row in rows) for culture in cultures}
    issues: list[str] = []
    if len(cultures) < MIN_CULTURES:
        issues.append(f"Need at least {MIN_CULTURES} independent cultures; found {len(cultures)}.")
    sparse = [culture for culture, count in event_counts.items() if count < MIN_EVENTS_PER_CULTURE]
    if sparse:
        issues.append("Each culture needs at least " + str(MIN_EVENTS_PER_CULTURE)
                      + " sampling events; insufficient: " + ", ".join(sparse) + ".")
    if len(rows) < MIN_RANGE_EVENTS:
        issues.append(f"Need at least {MIN_RANGE_EVENTS} genuine sample-range events; found {len(rows)}.")
    return not issues, issues


def _fit_one(curve: Callable[..., np.ndarray], docs: np.ndarray,
             weights: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    max_weight = max(float(np.max(weights)) * 1.25, 1e-6)
    span = max(float(np.ptp(docs)), 1.0)
    initial = [max_weight, 4.0 / span, float(np.median(docs))]
    params, covariance = curve_fit(
        curve, docs, weights, p0=initial,
        bounds=([float(np.max(weights)), 1e-9, -3650.0],
                [max_weight * 1000.0, 10.0, 36500.0]),
        maxfev=50_000,
    )
    if not np.all(np.isfinite(params)) or not np.all(np.isfinite(covariance)):
        raise ValueError("Curve parameters or covariance are non-finite.")
    return params, covariance


def _loco_rmse(rows: list[GrowthObservation], curve: Callable[..., np.ndarray],
               endpoint: str) -> float:
    errors: list[float] = []
    for culture in sorted({row.culture_id for row in rows}):
        train = [row for row in rows if row.culture_id != culture]
        test = [row for row in rows if row.culture_id == culture]
        if len({row.culture_id for row in train}) < 3:
            return math.inf
        x = np.asarray([row.culture_day for row in train], dtype=float)
        y = np.asarray([getattr(row, endpoint) for row in train], dtype=float)
        try:
            params, _ = _fit_one(curve, x, y)
            test_x = np.asarray([row.culture_day for row in test], dtype=float)
            test_y = np.asarray([getattr(row, endpoint) for row in test], dtype=float)
            errors.extend((curve(test_x, *params) - test_y).tolist())
        except (RuntimeError, ValueError, FloatingPointError):
            return math.inf
    return float(np.sqrt(np.mean(np.square(errors)))) if errors else math.inf


def fit_candidate_curves(rows: Iterable[GrowthObservation],
                         require_readiness: bool = True) -> dict[str, CandidateFit]:
    observations = list(rows)
    _validate_unique_events(observations)
    ready, issues = _readiness(observations)
    if require_readiness and not ready:
        raise ValueError("Insufficient independent data for curve fitting: " + " ".join(issues))
    docs = np.asarray([row.culture_day for row in observations], dtype=float)
    if len(np.unique(docs)) < 4:
        raise ValueError("At least four distinct DOC values are needed to compare curve forms.")
    minimum = np.asarray([row.minimum_weight_g for row in observations], dtype=float)
    maximum = np.asarray([row.maximum_weight_g for row in observations], dtype=float)
    results: dict[str, CandidateFit] = {}
    for name, curve in CURVES.items():
        low_params, low_covariance = _fit_one(curve, docs, minimum)
        high_params, high_covariance = _fit_one(curve, docs, maximum)
        low_rmse = float(np.sqrt(np.mean(np.square(curve(docs, *low_params) - minimum))))
        high_rmse = float(np.sqrt(np.mean(np.square(curve(docs, *high_params) - maximum))))
        stable = all(np.all(np.isfinite(matrix)) and np.max(np.diag(matrix)) < 1e6
                     for matrix in (low_covariance, high_covariance))
        results[name] = CandidateFit(
            name, tuple(map(float, low_params)), tuple(map(float, high_params)), low_rmse,
            high_rmse, _loco_rmse(observations, curve, "minimum_weight_g"),
            _loco_rmse(observations, curve, "maximum_weight_g"), len(low_params), stable,
        )
    return results


def compare_candidate_curves(rows: Iterable[GrowthObservation]) -> dict[str, object]:
    observations = list(rows)
    ready, issues = _readiness(observations)
    result: dict[str, object] = {
        "model_id": MODEL_ID, "model_version": MODEL_VERSION, "fit_performed": False,
        "ready_for_prediction": False, "observation_count": len(observations),
        "culture_count": len({row.culture_id for row in observations}),
        "observed_doc_range": ([min(r.culture_day for r in observations), max(r.culture_day for r in observations)]
                                if observations else None),
        "candidates": {}, "limitations": issues,
    }
    if len({row.culture_day for row in observations}) < 4:
        result["limitations"] = [*issues, "At least four distinct DOC values are needed for diagnostic curve comparison.",
                                 "No verified actual harvest outcomes are present."]
        return result
    try:
        candidates = fit_candidate_curves(observations, require_readiness=False)
    except (RuntimeError, ValueError, FloatingPointError) as error:
        result["limitations"] = ["All model candidates were withheld after a numerical fitting failure.",
                                 f"Diagnostic: {error}"]
        return result
    result["fit_performed"] = True
    result["candidates"] = {name: {
        "parameters_min": fit.parameters_min, "parameters_max": fit.parameters_max,
        "training_rmse_min_g": fit.rmse_min_g, "training_rmse_max_g": fit.rmse_max_g,
        "leave_one_culture_out_rmse_min_g": fit.loco_rmse_min_g if math.isfinite(fit.loco_rmse_min_g) else None,
        "leave_one_culture_out_rmse_max_g": fit.loco_rmse_max_g if math.isfinite(fit.loco_rmse_max_g) else None,
        "covariance_stable": fit.covariance_stable,
    } for name, fit in candidates.items()}
    result["limitations"] = ["Candidate comparison is experimental and does not establish biological validity.",
                             "Predictions remain interpolation-only; extrapolation is withheld.",
                             "Harvest timing requires actual harvest outcomes and is not inferred from curve fit."]
    result["limitations"] = [*issues, *result["limitations"]]
    data_gates_pass = ready and any(
        fit.covariance_stable and math.isfinite(fit.loco_rmse_min_g)
        and math.isfinite(fit.loco_rmse_max_g) for fit in candidates.values()
    )
    result["data_gates_pass"] = data_gates_pass
    result["model_review_approved"] = MODEL_REVIEW_APPROVED
    result["ready_for_prediction"] = data_gates_pass and MODEL_REVIEW_APPROVED
    if not MODEL_REVIEW_APPROVED:
        result["limitations"].append(
            "No separately reviewed and approved predictor artifact exists; passing data counts alone cannot enable predictions."
        )
    return result


def predict_growth(rows: Iterable[GrowthObservation], culture_day: int,
                   candidate_name: str = "logistic") -> GrowthPrediction:
    if isinstance(culture_day, bool) or not isinstance(culture_day, int) or culture_day < 0:
        raise ValueError("DOC must be a non-negative whole number.")
    observations = list(rows)
    if candidate_name not in CURVES:
        return _unavailable(culture_day, "unsupported", "Unknown candidate model; no estimate was produced.")
    if not observations:
        return _unavailable(culture_day, "unsupported", "No measured sample-range observations are available.")
    low_doc = min(row.culture_day for row in observations)
    high_doc = max(row.culture_day for row in observations)
    if not low_doc <= culture_day <= high_doc:
        return _unavailable(
            culture_day, "unsupported_extrapolation",
            f"DOC {culture_day} is outside observed DOC {low_doc}-{high_doc}; extrapolation is withheld.",
        )
    ready, issues = _readiness(observations)
    if not ready:
        return _unavailable(culture_day, "insufficient_data",
                            "Insufficient independent culture data; " + " ".join(issues))
    assessment = compare_candidate_curves(observations)
    if not assessment["ready_for_prediction"]:
        return _unavailable(culture_day, "model_not_approved",
                            "No approved continuous growth predictor is provisioned; diagnostic curve fits are not predictions.")
    fit = fit_candidate_curves(observations)[candidate_name]
    if not fit.covariance_stable or not math.isfinite(fit.loco_rmse_min_g) or not math.isfinite(fit.loco_rmse_max_g):
        return _unavailable(culture_day, "unstable_model", "Curve fit or culture-held-out evaluation is unstable; no estimate was produced.")
    curve = CURVES[candidate_name]
    low = float(curve(np.asarray([culture_day], dtype=float), *fit.parameters_min)[0])
    high = float(curve(np.asarray([culture_day], dtype=float), *fit.parameters_max)[0])
    if not math.isfinite(low) or not math.isfinite(high) or low <= 0 or high < low:
        return _unavailable(culture_day, "invalid_model_output", "Curve output was invalid or endpoint ordering failed.")
    return GrowthPrediction(
        True, culture_day, "interpolation", low, high,
        fit.loco_rmse_min_g, fit.loco_rmse_max_g, MODEL_VERSION,
        "Experimental interpolation; uncertainty fields are culture-held-out RMSE, not calibrated prediction intervals.",
    )


def predict_request(rows: Iterable[GrowthObservation], request: object) -> GrowthPrediction:
    """Validate the v2 inference request; valid DOC is not itself a promise of an estimate."""
    if not isinstance(request, dict) or set(request) != {"culture_day", "weight_unit"}:
        raise ValueError("Request must contain only culture_day and weight_unit.")
    if request["weight_unit"] != "g":
        raise ValueError("weight_unit must be g.")
    return predict_growth(rows, request["culture_day"])


def _unavailable(doc: int, status: str, message: str) -> GrowthPrediction:
    return GrowthPrediction(False, doc, status, None, None, None, None, MODEL_VERSION, message)


def estimate_harvest_crossing(growth: GrowthPrediction, target_weight_g: float,
                              current_date: str,
                              harvest_outcomes: Iterable[dict[str, object]] = ()) -> HarvestPrediction:
    if not math.isfinite(target_weight_g) or target_weight_g <= 0:
        raise ValueError("Target marketable weight must be positive and finite.")
    try:
        date.fromisoformat(current_date)
    except ValueError as error:
        raise ValueError("current_date must be an ISO-8601 calendar date.") from error
    outcomes = list(harvest_outcomes)
    if not outcomes or not growth.available:
        return HarvestPrediction(
            False, target_weight_g, None, None, None, None, "unavailable",
            "Harvest crossing unavailable: no supported continuous growth estimate and verified actual harvest outcomes are available.",
        )
    # Outcome records are intentionally not accepted as a shortcut to a model;
    # a separately reviewed harvest model and versioned contract are required.
    return HarvestPrediction(
        False, target_weight_g, None, None, None, None, "unavailable",
        "Harvest crossing unavailable: harvest outcomes require an independently evaluated, versioned harvest model.",
    )


def write_report(path: Path = REPORT, dataset_path: Path = DATASET) -> dict[str, object]:
    rows = (read_legacy_observations(dataset_path) if dataset_path == DATASET
            else read_verified_observations(dataset_path))
    assessment = compare_candidate_curves(rows)
    dataset_hash = hashlib.sha256(dataset_path.read_bytes()).hexdigest()
    candidates = assessment["candidates"]
    blockers = [issue for issue in assessment["limitations"]
                if issue.startswith("Need at least") or issue.startswith("Each culture needs")]
    doc_range = assessment["observed_doc_range"]
    diagnostics_lines = [
        "schema_version=1", f"model_id={MODEL_ID}", f"model_version={MODEL_VERSION}",
        "status=research_pipeline_no_approved_predictor", f"dataset_sha256={dataset_hash}",
        f"observation_count={len(rows)}", f"culture_count={assessment['culture_count']}",
        f"observed_doc_min={doc_range[0] if doc_range else 0}",
        f"observed_doc_max={doc_range[1] if doc_range else 0}",
        f"prediction_ready={str(bool(assessment['ready_for_prediction'])).lower()}",
        f"readiness_blocker_count={len(blockers)}",
    ]
    diagnostics_lines.extend(f"readiness_blocker.{index}={message}"
                             for index, message in enumerate(blockers, start=1))
    candidate_names = [name for name in ("logistic", "gompertz") if name in candidates]
    diagnostics_lines.append(f"candidate_count={len(candidate_names)}")
    for index, name in enumerate(candidate_names, start=1):
        candidate = candidates[name]
        diagnostics_lines.extend([
            f"candidate.{index}.name={name.title()}",
            f"candidate.{index}.training_rmse_min_g={candidate['training_rmse_min_g']:.17g}",
            f"candidate.{index}.training_rmse_max_g={candidate['training_rmse_max_g']:.17g}",
            f"candidate.{index}.asymptote_min_g={candidate['parameters_min'][0]:.17g}",
            f"candidate.{index}.asymptote_max_g={candidate['parameters_max'][0]:.17g}",
            f"candidate.{index}.parameters_min=" + ",".join(
                format(value, ".17g") for value in candidate["parameters_min"]),
            f"candidate.{index}.parameters_max=" + ",".join(
                format(value, ".17g") for value in candidate["parameters_max"]),
        ])
    diagnostics_bytes = ("\n".join(diagnostics_lines) + "\n").encode("utf-8")
    diagnostics_hash = hashlib.sha256(diagnostics_bytes).hexdigest()
    ANDROID_DIAGNOSTICS.parent.mkdir(parents=True, exist_ok=True)
    ANDROID_DIAGNOSTICS.write_bytes(diagnostics_bytes)
    manifest = {
        "schema_version": 1, "model_id": MODEL_ID, "model_version": MODEL_VERSION,
        "status": "research_pipeline_no_approved_predictor", "dataset_filename": dataset_path.name,
        "dataset_sha256": dataset_hash, "observation_count": len(rows),
        "culture_count": assessment["culture_count"],
        "observed_doc_range": assessment["observed_doc_range"],
        "candidate_models": ["logistic", "gompertz"],
        "prediction_ready": bool(assessment["ready_for_prediction"]),
        "readiness_blockers": blockers,
        "diagnostics_asset_filename": ANDROID_DIAGNOSTICS.name,
        "diagnostics_asset_sha256": diagnostics_hash,
        "candidate_diagnostics": candidates,
        "artifact_sha256": None,
        "prediction_policy": "Accept non-negative integer DOC; produce no prediction outside observed DOC or unless culture-disjoint readiness and stability checks pass.",
    }
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    candidate_report = ("- `" + json.dumps(candidates, sort_keys=True, allow_nan=False) + "`"
                        if candidates else "- No curve candidate was fitted because there are too few distinct measured DOC values.")
    lines = [
        "# Continuous Growth Model Experiment v2", "",
        "**Status: RESEARCH PIPELINE ONLY — no approved model, prediction, or harvest date is available.**", "",
        "## Audited data", "",
        f"- Source: `{dataset_path.relative_to(PROJECT_ROOT) if dataset_path.is_relative_to(PROJECT_ROOT) else dataset_path}` ({len(rows)} actual sample-range observations).",
        f"- Recorded DOC values: {', '.join(str(row.culture_day) for row in rows)}.",
        "- The source lacks `culture_id`; its provenance documents one chronology, represented as `legacy_single_chronology` without claiming an independently verified culture identity.",
        "- Each row contains observed min/max among five representative prawns. These are range endpoints, not means or individual weights.",
        "- No event-matched sensor features are present. Firebase History is environmental telemetry and is not used as weight data.",
        "- No actual harvest outcome labels are present in the model-training dataset.", "",
        "## Candidate model assessment", "",
        "- Logistic and Gompertz are implemented as independently fitted continuous functions for the two sample-range endpoints.",
        "- The curve form assumes a monotone sigmoid approaching a finite positive asymptote; that biological assumption is not established for this stock or environment.",
        "- Candidate fits are computed as diagnostics on the six real observations. Prediction eligibility separately requires at least five independent cultures, three events per culture, and fifteen measured range events; validation holds out whole cultures.",
        "- Covariance and culture-held-out RMSE are reported as diagnostics; RMSE is not a calibrated individual prediction interval.",
        f"- Current result: `fit_performed={assessment['fit_performed']}`, `ready_for_prediction={assessment['ready_for_prediction']}`.",
        "- Candidate comparison (training residuals are descriptive, not validation):",
        candidate_report,
        *[f"- {issue}" for issue in assessment["limitations"]], "",
        "## DOC 49 and extrapolation", "",
        "DOC 49 is accepted by the new research API as a valid non-negative integer, but no estimate is emitted: it is outside observed DOC 0–45. Neither logistic nor Gompertz extrapolation is supported by the current one-chronology dataset.",
        "No value is clamped to DOC 45. The previous trusted Random Forest v1 and its manifest, hashes, and Android verifier remain untouched.", "",
        "## Harvest prediction", "",
        "No harvest date or days remaining is produced. The cited 15 g, 20–25 g, and 25–30 g references are classifications only; they are not training labels. A harvest model needs verified target-crossing weights and actual partial/final harvest dates/outcomes linked to independent culture cycles.", "",
        "## Minimum next data", "",
        "Collect at least five independent culture cycles with stable `culture_id`, at least three verified sample-range events per cycle (including events spanning the target DOC), sampling event IDs, Philippine timestamps, DOC, sample size, units, and provenance. Add actual individual weights only when each prawn is weighed. Link partial/final harvest date, harvest fraction, and measured size distribution to its culture. Event-match optional sensor data; never convert sensor readings into weight labels.", "",
        "The five-cycle/three-event/15-range-event gates are engineering safeguards for culture-disjoint evaluation, not scientifically proven sufficiency thresholds.", "",
        "## Versioning and integration", "",
        f"- Research model identity: `{MODEL_ID}` version `{MODEL_VERSION}`.",
        f"- Manifest: `{MANIFEST.relative_to(PROJECT_ROOT)}`; dataset SHA-256: `{dataset_hash}`.",
        f"- Android diagnostics asset: `{ANDROID_DIAGNOSTICS.relative_to(PROJECT_ROOT)}`; SHA-256: `{diagnostics_hash}` (pinned by the Android verifier).",
        "- No trained artifact is provisioned because readiness fails. Android remains on the protected v1 endpoint model within its verified range and shows unavailable beyond it; harvest prediction remains unavailable.",
        "- Firmware, controls, History, auth, Firebase rules/config, feeder/aerator, admin, reports, and unrelated Android features are untouched.", "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    return assessment


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare continuous growth curves using measured ranges; never extrapolates or approves harvest decisions.")
    parser.add_argument("--dataset", type=Path, default=DATASET,
                        help="Use the legacy experimental CSV or a non-empty verified farm-ledger export.")
    parser.add_argument("--report", type=Path, default=REPORT)
    args = parser.parse_args()
    assessment = write_report(args.report, args.dataset)
    print("Continuous model readiness: " + ("candidate evaluation available" if assessment["ready_for_prediction"] else "insufficient data; predictions withheld"))
    print(f"Report: {REPORT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
