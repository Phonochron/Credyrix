"""Create versioned dashboard evidence from the approved database and Phase 4 artifacts."""

import argparse
import json
from pathlib import Path

from credyrix.config import PROJECT_ROOT
from credyrix.ingestion.source import inventory
from dashboard.services.analytics_service import collect
from dashboard.services.data_provider import read_transaction, settings, source_revision
from dashboard.services.model_service import reference


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def build_snapshots(model_root):
    config = settings()
    with read_transaction() as conn:
        source_revision(conn)
        data = collect(conn)
    approved = reference()
    experiment_dir = model_root / "artifacts/experiments"
    metric_dir = model_root / "artifacts/metrics"
    freeze = read(experiment_dir / "model_freeze.json")
    development_path = experiment_dir / "validation_results.json"
    development = read(development_path)
    test = read(metric_dir / "phase04_test_evaluation.json")
    explanations = read(metric_dir / "phase04_explanations.json")
    hashes_match = all(
        freeze[key] == approved[key]
        for key in ("model_sha256", "manifest_sha256", "protocol_sha256", "splits")
    )
    if (
        not hashes_match
        or inventory(development_path)["sha256"] != freeze["results_sha256"]
        or inventory(model_root / "artifacts/models/uci_phase04.joblib")["sha256"]
        != approved["model_sha256"]
        or test["model_sha256"] != approved["model_sha256"]
        or test["selected"] != approved["test"]
        or test["dummy"] != approved["dummy"]
        or test["bootstrap_ci"] != approved["bootstrap_ci"]
        or test["threshold"] != approved["threshold"]
        or {row["feature"] for row in explanations["global"]} != set(freeze["schema"])
    ):
        raise ValueError(
            "Phase 4 evidence does not match its approved aggregate reference"
        )
    data.update(
        version=config["snapshot_version"], snapshot_date=config["snapshot_date"]
    )
    payloads = {
        config["snapshot_path"]: data,
        config["model_evidence_path"]: {
            "freeze": {
                key: freeze[key]
                for key in (
                    "model_sha256",
                    "manifest_sha256",
                    "threshold",
                    "feature_set",
                )
            },
            "development": {
                key: development[key]
                for key in (
                    "experiments",
                    "selected",
                    "calibration",
                    "calibration_selected",
                    "threshold_sweep",
                )
            },
            "test": {
                key: test[key]
                for key in (
                    "selected",
                    "dummy",
                    "bootstrap_ci",
                    "threshold",
                    "test_rows",
                    "positives",
                    "roc",
                    "pr",
                    "reliability",
                    "subgroups",
                )
            },
            "explanations": {
                key: explanations[key]
                for key in ("global", "sample_rows", "units", "rank_spearman")
            },
        },
    }
    policy_path = PROJECT_ROOT / "configs/publication_allowlist.json"
    policy = read(policy_path)
    for relative, value in payloads.items():
        path = PROJECT_ROOT / relative
        write(path, value)
        policy["artifact_sha256"][relative] = inventory(path)["sha256"]
        print(f"{relative}: {policy['artifact_sha256'][relative]}")
    policy["paths"] = sorted(set(policy["paths"]) | payloads.keys())
    write(policy_path, policy)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-root", type=Path, required=True)
    build_snapshots(parser.parse_args().model_root)
