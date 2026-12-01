import json

import joblib
import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate

from credyrix.evaluation.metrics import classification, probability
from credyrix.evaluation.thresholds import choose
from credyrix.features.engineering import CHRONOLOGICAL, FEATURES, RAW, build
from credyrix.features.extraction import extract, split, split_summary
from credyrix.features.preprocessing import pipeline
from credyrix.ingestion.source import inventory
from credyrix.models.calibration import apply, select
from credyrix.models.inference import load_trusted, predict_probability
from credyrix.models.selection import select_candidate


def raw_features(rows=1):
    data = pd.DataFrame(0.0, columns=RAW, index=range(rows))
    data["credit_limit_ntd"] = 100.0
    return data


def test_client_population_is_stratified_and_disjoint():
    labels = pd.Series([0, 1] * 100)
    groups = split(labels)
    assert [len(index) for index in groups.values()] == [140, 30, 30]
    assert len(set().union(*groups.values())) == len(labels)
    assert [int(labels.loc[index].sum()) for index in groups.values()] == [70, 15, 15]
    assert split_summary(groups, labels) == split_summary(split(labels[::-1]), labels)
    with pytest.raises(ValueError, match="unique"):
        split(pd.concat([labels, labels]))
    with pytest.raises(ValueError, match="only uci_public_demo"):
        extract(None, "home_credit_research")


def test_feature_math_uses_calendar_order_and_keeps_signed_bills():
    raw = raw_features()
    april, may, june = CHRONOLOGICAL[:3]
    raw.loc[0, f"bill_ntd_{april}"] = 50
    raw.loc[0, f"bill_ntd_{may}"] = -10
    raw.loc[0, f"paid_ntd_{april}"] = 1000
    raw.loc[0, f"paid_ntd_{may}"] = 25
    raw.loc[0, f"paid_ntd_{june}"] = 50
    raw.loc[0, [f"repayment_status_{april}", f"repayment_status_{may}"]] = [1, 2]
    row = build(raw, "B").iloc[0]
    assert row[f"bill_ntd_{may}"] == -10
    assert row.mean_lagged_paid_bill_proxy == 0.5
    assert row.mean_utilization_proxy == pytest.approx(40 / 6 / 100)
    assert row.consecutive_positive == 1
    assert row.max_positive_delay == 2
    assert row.positive_status_share == pytest.approx(2 / 6)
    for forbidden in (
        "client_id",
        "default_payment_next_month",
        "sex_code",
        "age_years",
    ):
        with pytest.raises(ValueError, match="19 approved"):
            build(raw.assign(**{forbidden: 1}), "A")


def test_missing_and_invalid_values():
    raw = raw_features().assign(credit_limit_ntd=np.nan)
    derived = build(raw, "B").iloc[0]
    assert pd.isna(derived.mean_lagged_paid_bill_proxy)
    assert pd.isna(derived.mean_utilization_proxy)
    with pytest.raises(ValueError, match="positive"):
        build(raw.assign(credit_limit_ntd=0), "B")
    with pytest.raises(ValueError, match="finite"):
        build(raw.assign(credit_limit_ntd=np.inf), "A")


def test_cv_imputation_uses_only_each_training_fold():
    x = pd.DataFrame({"value": [np.nan, 0, 1, 2, 5, 20, 100, 200, 1000, 9999]})
    y = [0, 1] * 5
    cv = StratifiedKFold(5, shuffle=True, random_state=42)
    fitted = cross_validate(
        pipeline(LogisticRegression(), scale=True), x, y, cv=cv, return_estimator=True
    )
    for estimator, (train, _) in zip(fitted["estimator"], cv.split(x, y), strict=True):
        assert (
            estimator.named_steps["impute"].statistics_[0]
            == x.iloc[train].value.median()
        )
    assert (
        len({e.named_steps["impute"].statistics_[0] for e in fitted["estimator"]}) > 1
    )


def test_metrics_threshold_and_selection():
    y = [0, 1, 0, 1]
    p = [0.1, 0.7, 0.2, 0.5]
    assert probability(y, p)["average_precision"] == 1
    assert classification(y, p, 0.6)["fn"] == 1
    best, sweep = choose(y, p, {"start": 30, "stop": 60, "step": 10})
    assert len(sweep) == 4 and best["threshold"] == 0.5 and best["f1"] == 1
    candidates = [
        {"id": "E01", "model": "logistic", "validation": {"average_precision": 0.6}},
        {"id": "E05", "model": "xgboost", "validation": {"average_precision": 0.601}},
    ]
    assert select_candidate(candidates, 0.002)["id"] == "E01"
    assert select_candidate(candidates, 0.0001)["id"] == "E05"


def test_frozen_artifact_calibration_and_inference(tmp_path):
    raw = raw_features(12)
    raw["credit_limit_ntd"] = np.arange(10, 22, dtype=float)
    target = np.array([0, 1] * 6)
    estimator = pipeline(LogisticRegression(), scale=True).fit(build(raw, "A"), target)
    oof = np.linspace(0.05, 0.9, len(target))
    base = np.linspace(0.1, 0.85, len(target))
    method, calibrated, results = select(target, oof, target[::-1], base)
    assert set(results) == {"uncalibrated", "sigmoid", "isotonic"}
    assert method == min(results, key=lambda key: results[key]["brier"])
    p = apply(method, calibrated, base)
    assert ((p >= 0) & (p <= 1)).all()
    artifact = {
        "pipeline": estimator,
        "calibration_method": method,
        "calibrator": calibrated,
        "feature_set": "A",
        "schema": FEATURES["A"],
    }
    path, meta = tmp_path / "model.joblib", tmp_path / "freeze.json"
    joblib.dump(artifact, path)
    meta.write_text(json.dumps({"model_sha256": inventory(path)["sha256"]}))
    loaded = load_trusted(path, meta)
    np.testing.assert_allclose(
        predict_probability(artifact, raw), predict_probability(loaded, raw), atol=1e-10
    )
    with pytest.raises(ValueError, match="19 approved"):
        predict_probability(loaded, raw.drop(columns="credit_limit_ntd"))
    meta.write_text(json.dumps({"model_sha256": "wrong"}))
    with pytest.raises(ValueError, match="checksum"):
        load_trusted(path, meta)
