"""Fail-closed readiness audit for future culture-disjoint harvest research.

This evaluator does not train a harvest predictor. It verifies source contracts,
counts actual records, and defines deterministic culture-grouped holdout splits
only after sufficient data exists. No post-harvest fields enter growth features.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from typing import Iterable

from farm_measurement_intake import (
    CORRECTION_FIELDS, CORRECTION_LEDGER_PATH, HARVEST_FIELDS, HARVEST_LEDGER_FIELDS,
    HARVEST_LEDGER_PATH, MEASUREMENT_LEDGER_FIELDS, MEASUREMENT_LEDGER_PATH,
    MODEL_READY_FIELDS, MODEL_READY_PATH, REGISTRY_FIELDS, REGISTRY_PATH,
    validate_harvest_rows, validate_registry,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONTRACT_PATH = PROJECT_ROOT / "tools/data/prawnhub_harvest_research_contract_v1.json"
REPORT_PATH = PROJECT_ROOT / "tools/data/prawnhub_harvest_readiness_v1.md"
LEGACY_DATASET_PATH = PROJECT_ROOT / "tools/data/prawnhub_ml_training_dataset.csv"
MODEL_ID = "prawnhub-harvest-outcome-research"
MODEL_VERSION = "1.0.0-research"
MIN_CULTURES = 5
MIN_EVENTS_PER_CULTURE = 3
MIN_GROWTH_EVENTS = 15
MIN_CULTURES_PER_SPLIT = 2


def _read(path: Path, fields: list[str], label: str) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != fields:
            raise ValueError(f"{label} schema mismatch; expected exact v1 fields.")
        return list(reader)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_source_fingerprints(contract: dict[str, object], growth_path: Path = MODEL_READY_PATH,
                              harvest_path: Path = HARVEST_LEDGER_PATH) -> bool:
    """Fail closed when the evaluated source bytes differ from the contract."""
    if contract.get("growth_export_sha256") != _sha256(growth_path):
        raise ValueError("Growth dataset fingerprint mismatch; readiness contract is stale.")
    if contract.get("harvest_ledger_sha256") != _sha256(harvest_path):
        raise ValueError("Harvest dataset fingerprint mismatch; readiness contract is stale.")
    if contract.get("artifact_provisioned") is True or contract.get("artifact_sha256") is not None:
        raise ValueError("A harvest predictor artifact is not approved by this readiness contract.")
    return True


def _digest_sources(paths: Iterable[Path]) -> str:
    digest = hashlib.sha256()
    for path in sorted(paths, key=lambda item: item.as_posix()):
        digest.update(path.as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def grouped_holdout(culture_ids: Iterable[str]) -> dict[str, list[str]]:
    """Deterministic disjoint split; keep entire cultures together."""
    cultures = sorted(set(culture_ids))
    if len(cultures) < MIN_CULTURES_PER_SPLIT * 2:
        raise ValueError("At least two independent cultures are required in both train and held-out groups.")
    holdout_count = max(MIN_CULTURES_PER_SPLIT, round(len(cultures) * 0.2))
    holdout_count = min(holdout_count, len(cultures) - MIN_CULTURES_PER_SPLIT)
    holdout = cultures[-holdout_count:]
    train = cultures[:-holdout_count]
    if set(train) & set(holdout):
        raise AssertionError("Culture leakage in grouped split.")
    return {"train_cultures": train, "held_out_cultures": holdout}


def evaluate_readiness(registry_path: Path = REGISTRY_PATH,
                       measurement_path: Path = MEASUREMENT_LEDGER_PATH,
                       harvest_path: Path = HARVEST_LEDGER_PATH,
                       correction_path: Path = CORRECTION_LEDGER_PATH,
                       growth_path: Path = MODEL_READY_PATH) -> dict[str, object]:
    registry_rows = _read(registry_path, REGISTRY_FIELDS, "Culture registry")
    registry = validate_registry(registry_rows)
    measurement_rows = _read(measurement_path, MEASUREMENT_LEDGER_FIELDS, "Measurement ledger")
    harvest_rows = _read(harvest_path, HARVEST_LEDGER_FIELDS, "Harvest ledger")
    corrections = _read(correction_path, CORRECTION_FIELDS, "Correction ledger")
    growth_rows = _read(growth_path, MODEL_READY_FIELDS, "Verified growth export")

    # Strict source allowlists prevent post-harvest fields and telemetry leakage.
    if any(set(row) != set(MODEL_READY_FIELDS) for row in growth_rows):
        raise ValueError("Growth data contains fields outside the verified pre-outcome contract.")
    if corrections:
        corrected_ids = {row["sampling_event_id"] for row in corrections}
        if any(row["sampling_event_id"] in corrected_ids for row in growth_rows):
            raise ValueError("Corrected measurements must not enter harvest research features.")
    for row in growth_rows:
        if row["culture_id"] not in registry:
            raise ValueError("Growth export contains a culture without confirmed registry identity.")

    validated_harvest = validate_harvest_rows(
        [{field: row[field] for field in HARVEST_FIELDS} for row in harvest_rows],
        HARVEST_FIELDS, registry_rows,
    )
    for original, normalized in zip(harvest_rows, validated_harvest, strict=True):
        for field in ("min_weight_g", "max_weight_g", "mean_weight_g"):
            if original[field] != normalized[field]:
                raise ValueError(f"Harvest ledger normalized field {field} failed revalidation.")
    seen_outcomes: set[tuple[str, str, str]] = set()
    for event in validated_harvest:
        key = (event["culture_id"], event["harvest_date_ph"], event["harvest_type"])
        if key in seen_outcomes:
            raise ValueError("Duplicate harvest outcome for culture/date/type.")
        seen_outcomes.add(key)

    culture_counts: dict[str, int] = {}
    for event in growth_rows:
        culture_counts[event["culture_id"]] = culture_counts.get(event["culture_id"], 0) + 1
    growth_cultures = set(culture_counts)
    observed_docs = [int(row["culture_day"]) for row in growth_rows]
    outcomes_by_type = {
        kind: sum(row["harvest_type"] == kind for row in validated_harvest)
        for kind in ("partial", "final")
    }

    blockers: list[str] = []
    if not growth_rows:
        blockers.append("No verified model-ready growth events are available.")
    if not culture_counts:
        blockers.append("No farm-confirmed culture IDs are represented in verified growth data.")
    if len(culture_counts) < MIN_CULTURES:
        blockers.append(f"Need at least {MIN_CULTURES} independent growth cultures; found {len(culture_counts)}.")
    sparse = sorted(culture for culture, count in culture_counts.items() if count < MIN_EVENTS_PER_CULTURE)
    if sparse:
        blockers.append(f"Each growth culture needs at least {MIN_EVENTS_PER_CULTURE} verified events; insufficient: {', '.join(sparse)}.")
    elif not culture_counts:
        blockers.append(f"Each future confirmed culture must contribute at least {MIN_EVENTS_PER_CULTURE} verified pre-outcome growth events.")
    if len(growth_rows) < MIN_GROWTH_EVENTS:
        blockers.append(f"Need at least {MIN_GROWTH_EVENTS} verified range events; found {len(growth_rows)}.")
    if not validated_harvest:
        blockers.append("No actual verified partial or final harvest outcomes are available.")
    unmatched_outcome_cultures = sorted({row["culture_id"] for row in validated_harvest} - growth_cultures)
    if unmatched_outcome_cultures:
        blockers.append("Harvest outcome cultures lack verified pre-outcome growth events: "
                        + ", ".join(unmatched_outcome_cultures) + ".")
    if len(culture_counts) < MIN_CULTURES_PER_SPLIT * 2:
        blockers.append("Culture-disjoint evaluation needs at least two independent cultures in each split.")
    if not observed_docs:
        blockers.append("Observed growth DOC coverage is unavailable.")
    if not validated_harvest:
        status = "unavailable"
    elif blockers:
        status = "research_only_candidate"
    else:
        status = "eligible_for_internal_evaluation"
    split = grouped_holdout(culture_counts) if len(culture_counts) >= MIN_CULTURES_PER_SPLIT * 2 else None
    dataset_hash = _digest_sources((registry_path, measurement_path, correction_path, growth_path,
                                    harvest_path, LEGACY_DATASET_PATH))
    return {
        "schema_version": 1,
        "model_id": MODEL_ID,
        "model_version": MODEL_VERSION,
        "status": status,
        "target_definition": "Actual partial/final harvest event type and date, evaluated separately by type; not weight-threshold crossing or farm readiness.",
        "target_statistic": "Verified measured sample minimum/maximum endpoints and optional documented mean; never infer mean from endpoints.",
        "target_weight_g": None,
        "culture_id": None,
        "training_culture_count": len(culture_counts),
        "training_event_count": len(growth_rows),
        "observed_doc_range": [min(observed_docs), max(observed_docs)] if observed_docs else None,
        "harvest_outcome_count": len(validated_harvest),
        "partial_harvest_outcome_count": outcomes_by_type["partial"],
        "final_harvest_outcome_count": outcomes_by_type["final"],
        "validation_method": "Deterministic culture-grouped holdout; all events from a culture remain in one partition. Not run until readiness gates pass.",
        "validation_metrics": None,
        "grouped_split": split,
        "readiness_blockers": blockers,
        "source_dataset_sha256": dataset_hash,
        "growth_export_sha256": _sha256(growth_path),
        "harvest_ledger_sha256": _sha256(harvest_path),
        "artifact_sha256": None,
        "artifact_provisioned": False,
        "prediction_ready": False,
        "threshold_crossing_status": "unavailable: upstream growth model is not approved and target coverage is not validated",
        "culture_counts": culture_counts,
        "measurement_ledger_event_count": len(measurement_rows),
        "verified_growth_export_event_count": len(growth_rows),
        "legacy_single_chronology_event_count": _legacy_event_count(),
        "legacy_dataset_sha256": _sha256(LEGACY_DATASET_PATH),
    }


def _legacy_event_count() -> int:
    with LEGACY_DATASET_PATH.open(newline="", encoding="utf-8-sig") as handle:
        return sum(1 for _ in csv.DictReader(handle))


def write_report(report_path: Path = REPORT_PATH, contract_path: Path = CONTRACT_PATH) -> dict[str, object]:
    contract = evaluate_readiness()
    contract_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    contract_path.write_text(json.dumps(contract, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    growth_hash = contract["growth_export_sha256"]
    harvest_hash = contract["harvest_ledger_sha256"]
    blockers = "\n".join(f"- {blocker}" for blocker in contract["readiness_blockers"])
    split = contract["grouped_split"]
    split_text = (f"- Deterministic disjoint holdout: train cultures `{', '.join(split['train_cultures'])}`; "
                  f"held out `{', '.join(split['held_out_cultures'])}`. No split was used for fitting." if split
                  else "- No split assigned: insufficient distinct confirmed culture IDs.")
    report_path.write_text("\n".join([
        "# Harvest Outcome Research Readiness v1", "",
        f"**Status: `{contract['status']}`; no harvest predictor was trained or provisioned.**", "",
        "## Audited source counts", "",
        f"- Measurement ledger events: {contract['measurement_ledger_event_count']}",
        f"- Verified model-ready growth events: {contract['verified_growth_export_event_count']}",
        f"- Legacy chronology: {contract['legacy_single_chronology_event_count']} range rows, not treated as independent confirmed cultures (SHA-256 `{contract['legacy_dataset_sha256']}`)",
        f"- Confirmed cultures represented in growth: {contract['training_culture_count']}",
        f"- Actual verified harvest outcomes: {contract['harvest_outcome_count']} (partial {contract['partial_harvest_outcome_count']}, final {contract['final_harvest_outcome_count']})",
        f"- Observed growth DOC range: `{contract['observed_doc_range']}`", "",
        "## Readiness blockers", "", blockers, "",
        "## Target and evaluation contract", "",
        "The target is an actual partial/final harvest event date and type, not a mathematical weight-threshold crossing and not a farm management/readiness decision. Growth features are limited to verified pre-outcome sample-range events; the modeled statistic is minimum/maximum, with mean available only when directly documented or computed from a complete set of individually measured prawns.",
        "Partial and final outcomes remain distinct. No post-harvest fields, sensor telemetry, or future measurements may leak into training features. Metrics would report date error in days and separately evaluate each outcome type using culture-grouped holdout; uncertainty calibration is not claimed without adequate independent data.",
        split_text, "",
        "## Threshold crossing", "",
        "The separate weight-threshold crossing path is unavailable because the upstream continuous growth model is not approved for prediction and there is no validated target coverage. Reference categories (15 g, 20–25 g, 25–30 g) are not universal biological thresholds. A future crossing estimate must name its sample statistic, remain inside validated DOC/weight evidence, report asymptote-unreachable targets explicitly, and must not be called an actual harvest date or harvest readiness.", "",
        "## Reproducibility and safeguards", "",
        f"- Source bundle SHA-256: `{contract['source_dataset_sha256']}`",
        f"- Growth export SHA-256: `{growth_hash}`",
        f"- Actual harvest ledger SHA-256: `{harvest_hash}`",
        "- Predictor artifact: absent; artifact fingerprint is null.",
        "- Five cultures / three events per culture / fifteen events remain engineering safeguards only, not scientific sufficiency claims.",
        "- Android continues to show harvest prediction unavailable: no actual harvest outcomes, insufficient independent culture records, and no approved artifact.",
        "- Existing Random Forest v1, Growth behavior, Machine70 diagnostics, Machine71 measurement ledger, and protected controls are unchanged.", "",
    ]) + "\n", encoding="utf-8")
    return contract


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit harvest model readiness without fitting or fabricating outcomes.")
    parser.add_argument("--report", type=Path, default=REPORT_PATH)
    parser.add_argument("--contract", type=Path, default=CONTRACT_PATH)
    args = parser.parse_args()
    result = write_report(args.report, args.contract)
    print(f"Harvest model status: {result['status']}; outcomes={result['harvest_outcome_count']}; predictor=not provisioned")
    print(f"Report: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
