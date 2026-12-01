"""Load trusted frozen artifacts and estimate an educational probability."""

import json

import joblib
import numpy as np

from credyrix.features.engineering import FEATURES, build
from credyrix.ingestion.source import inventory
from credyrix.models.calibration import apply


def load_trusted(path, metadata_path):
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    if inventory(path)["sha256"] != metadata["model_sha256"]:
        raise ValueError("Frozen model artifact checksum mismatch")
    artifact = joblib.load(path)
    if artifact["schema"] != FEATURES[artifact["feature_set"]]:
        raise ValueError("Frozen artifact schema differs from this implementation")
    return artifact


def predict_probability(artifact, raw):
    frame = build(raw, artifact["feature_set"])
    if list(frame.columns) != artifact["schema"]:
        raise ValueError("Inference feature schema mismatch")
    base = artifact["pipeline"].predict_proba(frame)[:, 1]
    p = apply(artifact["calibration_method"], artifact["calibrator"], base)
    if not np.isfinite(p).all() or ((p < 0) | (p > 1)).any():
        raise ValueError("Nonfinite or invalid predicted probability")
    return p
