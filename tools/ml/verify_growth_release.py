"""Reproducible, offline verification entry point for Growth and model evidence.

This checks checked-in fingerprints and source contracts before running the
existing Python/Android suites. It never contacts Firebase or writes farm data.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "tools" / "data"
ML = ROOT / "tools" / "ml"
VERIFIED_GROWTH_FIELDS = [
    "sampling_event_id", "culture_id", "culture_start_date_ph", "sampling_date_ph",
    "culture_day", "sample_size_prawns", "min_weight_g", "max_weight_g", "mean_weight_g",
    "weight_target_semantics", "weight_target_provenance", "source_reference", "verified_by",
]
HARVEST_FIELDS = [
    "harvest_event_id", "culture_id", "culture_start_date_ph", "harvest_date_ph", "culture_day",
    "harvest_type", "harvest_fraction", "harvested_count", "harvested_biomass_kg",
    "sample_size_prawns", "reported_min_weight", "reported_max_weight", "reported_mean_weight",
    "reported_weight_unit", "individual_weights_reported_json", "weight_target_semantics",
    "weight_target_provenance", "source_reference", "supplied_by", "verified_by",
    "verification_status", "recorded_at_ph", "record_status", "min_weight_g", "max_weight_g",
    "mean_weight_g",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def csv_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError(f"CSV has no header: {path.relative_to(ROOT)}")
        return list(reader.fieldnames), list(reader)


def verify_sources() -> list[str]:
    """Fail closed on changed fingerprints, malformed schemas, or changed legacy rows."""
    findings: list[str] = []
    dataset = DATA / "prawnhub_ml_training_dataset.csv"
    manifest_path = ML / "artifacts" / "continuous_growth_v2_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    dataset_hash = sha256(dataset)
    if dataset_hash != manifest["dataset_sha256"]:
        raise ValueError("Continuous-growth source fingerprint differs from its manifest.")
    fields, observations = csv_rows(dataset)
    if fields != ["sampling_date_ph", "culture_day", "sample_size_prawns", "minWeightG",
                  "maxWeightG", "reported_range", "weight_target_provenance", "weight_target_semantics"]:
        raise ValueError("Legacy dataset schema changed; review before using the release gate.")
    expected = [
        ("2026-10-01", "0", "0.0007", "0.001"),
        ("2026-10-08", "7", "0.01", "0.015"),
        ("2026-10-15", "14", "0.08", "0.25"),
        ("2026-10-22", "21", "0.6", "0.8"),
        ("2026-10-31", "30", "0.8", "1.0"),
        ("2026-11-15", "45", "1.2", "1.5"),
    ]
    actual = [(row["sampling_date_ph"], row["culture_day"], row["minWeightG"], row["maxWeightG"])
              for row in observations]
    if actual != expected or len(observations) != 6:
        raise ValueError("The six original observed sample-range rows or their order changed.")
    if any(row["sample_size_prawns"] != "5" or float(row["minWeightG"]) <= 0
           or float(row["minWeightG"]) > float(row["maxWeightG"])
           or row["weight_target_provenance"] != "farm_manual_representative_sample_range"
           or row["weight_target_semantics"] !=
           "observed_low_high_range_of_five_representative_prawns_not_mean" for row in observations):
        raise ValueError("Legacy sample size, endpoints, provenance, or range semantics changed.")
    if (manifest["observation_count"] != len(observations) or manifest["culture_count"] != 1
            or manifest["observed_doc_range"] != [0, 45]):
        raise ValueError("Continuous-growth manifest counts or DOC domain disagree with the canonical data.")
    findings.append(f"Legacy dataset: 6 observations, DOC 0–45, SHA-256 {dataset_hash}.")

    diagnostics = ROOT / "app/src/main/assets/ml/continuous_growth_v2_diagnostics.properties"
    if sha256(diagnostics) != manifest["diagnostics_asset_sha256"]:
        raise ValueError("Android research diagnostics fingerprint differs from its manifest.")
    if manifest["prediction_ready"] is not False or manifest["artifact_sha256"] is not None:
        raise ValueError("Continuous-growth contract unexpectedly enables an approved predictor.")

    rf_properties = ROOT / "app/src/main/assets/ml/endpoint_range_rf_v1.manifest.properties"
    rf = dict(line.split("=", 1) for line in rf_properties.read_text(encoding="utf-8").splitlines()
              if line and not line.startswith("#"))
    rf_asset = ROOT / "app/src/main/assets/ml" / rf["exported_inference_artifact_filename"]
    if sha256(rf_asset) != rf["exported_inference_artifact_sha256"]:
        raise ValueError("Protected RF v1 inference asset fingerprint mismatch.")
    if rf["dataset_sha256"] != dataset_hash:
        raise ValueError("RF v1 manifest is not tied to the audited source dataset.")
    original_model = ML / "artifacts" / rf["original_model_artifact_filename"]
    if sha256(original_model) != rf["original_model_artifact_sha256"]:
        raise ValueError("RF v1 original model artifact fingerprint mismatch.")
    if rf["status"] != "experimental_not_validated_not_for_farm_decisions":
        raise ValueError("RF v1 status no longer describes the checked-in experimental model.")

    contract = json.loads((DATA / "prawnhub_harvest_research_contract_v1.json").read_text(encoding="utf-8"))
    growth_export = DATA / "prawnhub_verified_growth_dataset_v1.csv"
    harvest_ledger = DATA / "farm_harvest_outcome_ledger_v1.csv"
    if sha256(growth_export) != contract["growth_export_sha256"]:
        raise ValueError("Verified growth export fingerprint differs from harvest contract.")
    if sha256(harvest_ledger) != contract["harvest_ledger_sha256"]:
        raise ValueError("Harvest ledger fingerprint differs from harvest contract.")
    if contract["prediction_ready"] or contract["artifact_provisioned"] or contract["artifact_sha256"] is not None:
        raise ValueError("Harvest contract unexpectedly provisions a predictor.")
    growth_fields, verified_rows = csv_rows(growth_export)
    harvest_fields, harvest_rows = csv_rows(harvest_ledger)
    registry_fields, registry = csv_rows(DATA / "verified_culture_registry_v1.csv")
    if growth_fields != VERIFIED_GROWTH_FIELDS:
        raise ValueError("Verified growth export schema differs from its v1 contract.")
    if harvest_fields != HARVEST_FIELDS:
        raise ValueError("Harvest ledger schema differs from its v1 contract.")
    if not registry_fields or "culture_id" not in registry_fields or "confirmation_status" not in registry_fields:
        raise ValueError("Culture registry schema is missing identity or confirmation fields.")
    if verified_rows or harvest_rows:
        raise ValueError("This release gate expects empty verified growth and harvest ledgers; audit new rows first.")
    confirmed_cultures = sum(row.get("confirmation_status") == "confirmed" for row in registry)
    findings.append(f"Verified model-ready events: 0; confirmed registry cultures: {confirmed_cultures}; "
                    f"actual harvest outcomes: 0; harvest prediction withheld.")
    findings.append(f"RF v1 inference asset verified: SHA-256 {sha256(rf_asset)}; DOC domain 0–45 only.")
    return findings


def run(command: list[str], cwd: Path = ROOT) -> int:
    print("$ " + subprocess.list2cmdline(command), flush=True)
    return subprocess.run(command, cwd=cwd, env=os.environ.copy(), check=False).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true", help="verify data and fingerprints without running suites")
    args = parser.parse_args()
    try:
        for finding in verify_sources():
            print(f"PASS: {finding}")
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(f"FAIL: source verification: {error}", file=sys.stderr)
        return 2
    if args.check_only:
        return 0

    python_tests = [
        "tools.ml.test_continuous_growth_experiment",
        "tools.ml.test_endpoint_range_experiment",
        "tools.ml.test_inference_contract",
        "tools.ml.test_provision_endpoint_range_manifest",
        "tools.ml.test_export_android_endpoint_model",
        "tools.ml.test_harvest_readiness",
        "tools.ml.test_farm_measurement_intake",
        "tools.ml.test_assess_multiculture_readiness",
        "tools.ml.test_validate_ml_observation_collection",
    ]
    result = run([sys.executable, "-m", "unittest", *python_tests])
    if result:
        return result

    if sys.platform == "win32":
        wrapper = "gradlew.bat"
        prefix = ["cmd.exe", "/d", "/c", wrapper]
    else:
        wrapper = "./gradlew"
        prefix = [wrapper]
    for task in ("testDebugUnitTest", "assembleDebug"):
        result = run([*prefix, task])
        if result:
            return result
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
