"""Verify known model bytes and provide educational demonstration scenarios."""

import json
import os
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

import joblib
import pandas as pd
import streamlit as st

from credyrix.config import PROJECT_ROOT
from credyrix.features.engineering import CHRONOLOGICAL, FEATURES, build
from credyrix.ingestion.source import inventory
from credyrix.models.inference import predict_probability
from dashboard.services.data_provider import DataUnavailable, settings, verified_json
from dashboard.services.model_assets import (
    FREEZE_SHA256,
    ModelAssetError,
    release_asset,
)

SCENARIOS = ("Regular recorded payments", "Repeated delayed-status codes")


def scenario(name, limit=120_000):
    if name not in SCENARIOS:
        raise ValueError("Choose an approved example scenario.")
    delayed = name == SCENARIOS[1]
    row = {"credit_limit_ntd": limit}
    for i, month in enumerate(CHRONOLOGICAL):
        row[f"repayment_status_{month}"] = min(i, 3) if delayed else -1
        row[f"bill_ntd_{month}"] = 18_000 + 2_000 * i
        row[f"paid_ntd_{month}"] = 2_000 if delayed else 18_000 + 2_000 * i
    return pd.DataFrame([row])


def reference():
    return verified_json(settings()["model_reference"])


def evidence():
    result = verified_json(settings()["model_evidence_path"])
    if result["freeze"]["model_sha256"] != reference()["model_sha256"]:
        raise DataUnavailable(
            "Model evaluation evidence does not match the approved reference."
        )
    return result


@st.cache_resource(max_entries=3, show_spinner=False)
def cached_model(path, expected_hash):
    content = path.read_bytes()
    if sha256(content).hexdigest() != expected_hash:
        raise ValueError("The model failed its fingerprint check.")
    return joblib.load(BytesIO(content))


@st.cache_resource(max_entries=1, show_spinner=False)
def release_model(model_id, freeze_id, model_hash, _token):
    model = release_asset(model_id, _token, 94071, model_hash)
    freeze = release_asset(freeze_id, _token, 2806, FREEZE_SHA256)
    with TemporaryDirectory(prefix="credyrix-model-") as directory:
        root = Path(directory)
        for path, payload in (
            (root / "artifacts/models/uci_phase04.joblib", model),
            (root / "artifacts/experiments/model_freeze.json", freeze),
        ):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
        return trusted_model(root)


def trusted_model(root=None):
    configured_root = os.environ.get("CREDYRIX_DASHBOARD_MODEL_ROOT")
    base = Path(root or configured_root or PROJECT_ROOT)
    path = base / "artifacts/models/uci_phase04.joblib"
    metadata = base / "artifacts/experiments/model_freeze.json"
    try:
        approved = reference()
        if (
            root is None
            and not configured_root
            and not path.exists()
            and not metadata.exists()
        ):
            model_id = os.environ.get("CREDYRIX_MODEL_ASSET_ID")
            freeze_id = os.environ.get("CREDYRIX_FREEZE_ASSET_ID")
            token = os.environ.get("CREDYRIX_GITHUB_ASSET_TOKEN")
            if model_id and freeze_id and token:
                return release_model(
                    model_id, freeze_id, approved["model_sha256"], token
                )
            raise DataUnavailable(
                "Model access is not configured. Add both model asset IDs and the GitHub read-only token to the app's Secrets."
            )
        freeze = json.loads(metadata.read_text(encoding="utf-8"))
        for key in (
            "model_sha256",
            "manifest_sha256",
            "protocol_sha256",
            "feature_set",
            "threshold",
        ):
            if freeze[key] != approved[key]:
                raise ValueError("Model metadata mismatch.")
        if (
            freeze["schema"] != FEATURES[approved["feature_set"]]
            or freeze["preprocessing"]
            != {"imputer": "training median", "steps": ["impute", "model"]}
            or inventory(path)["sha256"] != approved["model_sha256"]
        ):
            raise ValueError("Unrecognized model schema, preprocessing or artifact.")
        artifact = cached_model(path, approved["model_sha256"])
        if (
            artifact["schema"] != freeze["schema"]
            or artifact["experiment"] != approved["experiment"]
            or artifact["threshold"] != approved["threshold"]
            or artifact["calibration_method"] != approved["calibration"]
            or list(artifact["pipeline"].named_steps) != ["impute", "model"]
            or artifact["pipeline"].named_steps["impute"].strategy != "median"
        ):
            raise ValueError("Frozen model configuration mismatch.")
        return artifact
    except ModelAssetError as error:
        raise DataUnavailable(str(error)) from None
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise DataUnavailable(
            "Inference is disabled. A verified local or approved hosted credit risk model is required."
        ) from error


def score(artifact, raw):
    from credyrix.evaluation.explainability import contributions

    probability = float(predict_probability(artifact, raw)[0])
    pipeline = artifact["pipeline"]
    frame = pipeline[:-1].transform(build(raw, artifact["feature_set"]))
    values, units = contributions(pipeline.named_steps["model"], frame, frame)
    top = sorted(
        zip(frame.columns, values[0], strict=True), key=lambda item: -abs(item[1])
    )[:6]
    return {
        "probability": probability,
        "threshold": artifact["threshold"],
        "contributions": [
            {"Feature": name, "Contribution": float(value)} for name, value in top
        ],
        "units": units,
    }
