"""Evaluate the frozen model once. This entry point never trains or selects it."""

import json

import numpy as np
from sklearn.metrics import precision_recall_curve, roc_curve

from credyrix.config import PROJECT_ROOT
from credyrix.evaluation.explainability import explain
from credyrix.evaluation.metrics import (
    bootstrap,
    classification,
    probability,
    reliability,
)
from credyrix.evaluation.subgroup_analysis import audit
from credyrix.features.extraction import split, split_summary
from credyrix.ingestion.source import inventory
from credyrix.models.inference import load_trusted, predict_probability
from credyrix.models.training import (
    FREEZE_PATH,
    MODEL_PATH,
    RESULTS_PATH,
    configuration,
    protocol_fingerprints,
    read_population,
    write_json,
)

METRICS = PROJECT_ROOT / "artifacts/metrics"
EVALUATION = METRICS / "phase04_test_evaluation.json"
EXPLANATIONS = METRICS / "phase04_explanations.json"


def run():
    if EVALUATION.exists():
        raise FileExistsError(
            "Final evaluation already exists. Inspect its frozen results."
        )
    config = configuration()
    freeze = json.loads(FREEZE_PATH.read_text(encoding="utf-8"))
    original_hash = freeze["model_sha256"]
    if (
        freeze["protocol_sha256"] != protocol_fingerprints()
        or inventory(RESULTS_PATH)["sha256"] != freeze["results_sha256"]
    ):
        raise ValueError(
            "Protocol or development results no longer match the frozen record"
        )
    artifact = load_trusted(MODEL_PATH, FREEZE_PATH)
    raw, target, demographics, manifest = read_population()
    groups = split(target, config["seed"])
    if (
        manifest != freeze["manifest_sha256"]
        or split_summary(groups, target) != freeze["splits"]
    ):
        raise ValueError("Modeling source or split no longer matches the frozen record")
    if (
        artifact["threshold"] != freeze["threshold"]
        or artifact["experiment"] != freeze["selected"]
    ):
        raise ValueError("Frozen artifact and metadata disagree")

    explanations = explain(
        artifact,
        raw.loc[groups["train"]],
        raw.loc[groups["validation"]],
        config["seed"],
    )
    write_json(EXPLANATIONS, explanations)
    held_out = groups["test"]
    test = raw.loc[held_out]
    y = target.loc[held_out]
    p = predict_probability(artifact, test)
    loaded_again = load_trusted(MODEL_PATH, FREEZE_PATH)
    repeated = predict_probability(loaded_again, test)
    np.testing.assert_allclose(p, repeated, atol=1e-10, rtol=0)
    dummy = np.full(len(p), artifact["training_prior"])
    fpr, tpr, _ = roc_curve(y, p)
    precision, recall, _ = precision_recall_curve(y, p)
    threshold = artifact["threshold"]
    result = {
        "profile": freeze["profile"],
        "model_sha256": original_hash,
        "experiment": artifact["experiment"],
        "test_rows": len(p),
        "positives": int(y.sum()),
        "threshold": threshold,
        "selected": {**probability(y, p), **classification(y, p, threshold)},
        "dummy": {**probability(y, dummy), **classification(y, dummy, 0.5)},
        "bootstrap_ci": bootstrap(
            y, p, dummy, config["bootstrap_samples"], config["seed"]
        ),
        "reliability": reliability(y, p),
        "dummy_reliability": reliability(y, dummy),
        "roc": {"fpr": fpr.tolist(), "tpr": tpr.tolist()},
        "pr": {"recall": recall.tolist(), "precision": precision.tolist()},
        "subgroups": audit(demographics.loc[held_out], y, p, threshold),
        "reloaded_max_absolute_difference": float(np.max(np.abs(p - repeated))),
    }
    if inventory(MODEL_PATH)["sha256"] != original_hash:
        raise ValueError("Frozen model artifact changed during evaluation")
    write_json(EVALUATION, result)
    print(
        json.dumps(
            {k: result[k] for k in ("experiment", "selected", "dummy", "bootstrap_ci")},
            indent=2,
        )
    )


if __name__ == "__main__":
    run()
