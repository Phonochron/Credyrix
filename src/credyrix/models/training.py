"""Run the bounded candidate matrix and freeze the development winner."""

import importlib.metadata
import json
import platform
from time import perf_counter

import joblib
import numpy as np
import yaml
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_val_score
from xgboost import XGBClassifier

from credyrix.config import PROJECT_ROOT
from credyrix.database.connection import database
from credyrix.evaluation.metrics import probability
from credyrix.evaluation.thresholds import choose
from credyrix.features.engineering import FEATURES, build
from credyrix.features.extraction import extract, split, split_summary
from credyrix.features.preprocessing import pipeline
from credyrix.ingestion.source import inventory
from credyrix.models.baseline import prior_classifier
from credyrix.models.calibration import apply, select
from credyrix.models.selection import select_candidate

EXPERIMENTS = PROJECT_ROOT / "artifacts/experiments"
MODEL_PATH = PROJECT_ROOT / "artifacts/models/uci_phase04.joblib"
FREEZE_PATH = EXPERIMENTS / "model_freeze.json"
RESULTS_PATH = EXPERIMENTS / "validation_results.json"


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def configuration():
    return yaml.safe_load(
        (PROJECT_ROOT / "configs/model.yaml").read_text(encoding="utf-8")
    )


def protocol_fingerprints():
    return {
        path: inventory(PROJECT_ROOT / path)["sha256"]
        for path in (
            "configs/model.yaml",
            "docs/EXPERIMENT_PROTOCOL.md",
            "docs/FEATURE_CATALOG.md",
        )
    }


def read_population():
    with database() as engine, engine.begin() as conn:
        conn.exec_driver_sql(
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
        )
        return extract(conn)


def make_model(name, options, seed):
    if name == "dummy":
        return pipeline(prior_classifier())
    if name == "logistic":
        return pipeline(
            LogisticRegression(max_iter=1000, random_state=seed, **options), scale=True
        )
    if name == "forest":
        return pipeline(
            RandomForestClassifier(
                n_estimators=100,
                min_samples_leaf=30,
                n_jobs=2,
                random_state=seed,
                **options,
            )
        )
    if name == "xgboost":
        return pipeline(
            XGBClassifier(
                n_estimators=120,
                learning_rate=0.05,
                tree_method="hist",
                n_jobs=2,
                random_state=seed,
                **options,
            )
        )
    raise ValueError("Unrecognized experiment model")


def fit_candidates(x_train, y_train, x_val, y_val, config):
    seed = config["seed"]
    cv = StratifiedKFold(n_splits=config["folds"], shuffle=True, random_state=seed)
    train = {name: build(x_train, name) for name in FEATURES}
    val = {name: build(x_val, name) for name in FEATURES}
    results = []
    for id_, experiment in config["experiments"].items():
        start = perf_counter()
        name, feature_set = experiment["model"], experiment["features"]
        candidates = []
        for options in experiment["options"]:
            estimator = make_model(name, options, seed)
            scores = cross_val_score(
                estimator,
                train[feature_set],
                y_train,
                scoring="average_precision",
                cv=cv,
                error_score="raise",
            )
            candidates.append(
                {
                    "parameters": options,
                    "fold_ap": scores.tolist(),
                    "mean_ap": float(scores.mean()),
                }
            )
        best = max(candidates, key=lambda row: row["mean_ap"])
        estimator = make_model(name, best["parameters"], seed)
        estimator.fit(train[feature_set], y_train)
        scores = estimator.predict_proba(val[feature_set])[:, 1]
        results.append(
            {
                "id": id_,
                "model": name,
                "feature_set": feature_set,
                "presets": candidates,
                "selected_parameters": best["parameters"],
                "selected_cv_ap": best["mean_ap"],
                "estimator_parameters": {
                    key: (
                        "NaN" if isinstance(value, float) and np.isnan(value) else value
                    )
                    for key, value in estimator.named_steps["model"]
                    .get_params()
                    .items()
                },
                "validation": probability(y_val, scores),
                "duration_seconds": round(perf_counter() - start, 3),
            }
        )
        print(
            f"{id_} completed: validation AP {results[-1]['validation']['average_precision']:.4f}",
            flush=True,
        )

    selected = select_candidate(results, config["selection_ap_tolerance"])
    feature_set = selected["feature_set"]
    fitted = make_model(selected["model"], selected["selected_parameters"], seed)
    oof = cross_val_predict(
        fitted, train[feature_set], y_train, cv=cv, method="predict_proba"
    )[:, 1]
    fitted.fit(train[feature_set], y_train)
    base = fitted.predict_proba(val[feature_set])[:, 1]
    method, calibrator, comparison = select(y_train, oof, y_val, base)
    p = apply(method, calibrator, base)
    operating, sweep = choose(y_val, p, config["thresholds"])
    artifact = {
        "pipeline": fitted,
        "feature_set": feature_set,
        "schema": FEATURES[feature_set],
        "calibration_method": method,
        "calibrator": calibrator,
        "threshold": operating["threshold"],
        "training_prior": float(np.mean(y_train)),
        "experiment": selected["id"],
    }
    return artifact, {
        "experiments": results,
        "selected": selected["id"],
        "calibration": comparison,
        "calibration_selected": method,
        "threshold": operating,
        "threshold_sweep": sweep,
    }


def run():
    if MODEL_PATH.exists() or FREEZE_PATH.exists():
        raise FileExistsError(
            "Frozen model already exists. Preserve it and use a clean worktree for replication."
        )
    config = configuration()
    raw, target, _, manifest = read_population()
    groups = split(target, config["seed"])
    summary = split_summary(groups, target)
    expected = {"train": 21000, "validation": 4500, "test": 4500}
    if (
        len(target) != 30000
        or int(target.sum()) != 6636
        or {k: v["rows"] for k, v in summary.items()} != expected
    ):
        raise ValueError(
            "UCI modeling and split populations do not match the approved snapshot"
        )
    train, val = groups["train"], groups["validation"]
    # Only development data is passed to the model and preprocessing routines.
    artifact, results = fit_candidates(
        raw.loc[train], target.loc[train], raw.loc[val], target.loc[val], config
    )
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(artifact, MODEL_PATH, compress=3)
    write_json(RESULTS_PATH, results)
    write_json(
        FREEZE_PATH,
        {
            "profile": "uci_public_demo",
            "manifest_sha256": manifest,
            "splits": summary,
            "raw_missing": {
                column: int(count) for column, count in raw.isna().sum().items()
            },
            "seed": config["seed"],
            "folds": config["folds"],
            "selected": artifact["experiment"],
            "feature_set": artifact["feature_set"],
            "schema": artifact["schema"],
            "preprocessing": {
                "imputer": "training median",
                "steps": list(artifact["pipeline"].named_steps),
            },
            "calibration_method": artifact["calibration_method"],
            "threshold": artifact["threshold"],
            "model_sha256": inventory(MODEL_PATH)["sha256"],
            "results_sha256": inventory(RESULTS_PATH)["sha256"],
            "protocol_sha256": protocol_fingerprints(),
            "python": platform.python_version(),
            "packages": {
                name: importlib.metadata.version(name)
                for name in (
                    "numpy",
                    "pandas",
                    "scikit-learn",
                    "xgboost",
                    "shap",
                    "joblib",
                )
            },
        },
    )
