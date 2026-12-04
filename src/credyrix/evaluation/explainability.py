"""Explain the frozen base estimator on bounded development samples."""

import numpy as np
from scipy.stats import spearmanr
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from xgboost import DMatrix, XGBClassifier

from credyrix.features.engineering import build
from credyrix.models.inference import predict_probability


def contributions(model, frame, background):
    if isinstance(model, XGBClassifier):
        booster = model.get_booster()
        matrix = DMatrix(frame)
        values = booster.predict(matrix, pred_contribs=True)
        expected = booster.predict(matrix, output_margin=True)
        np.testing.assert_allclose(values.sum(axis=1), expected, rtol=1e-5, atol=1e-5)
        return values[:, :-1], "raw log-odds"
    if isinstance(model, LogisticRegression):
        import shap

        result = shap.LinearExplainer(model, background)(frame)
        expected = model.decision_function(frame)
        np.testing.assert_allclose(
            result.values.sum(axis=1) + result.base_values, expected, atol=1e-7
        )
        return result.values, "raw log-odds"
    if isinstance(model, RandomForestClassifier):
        import shap

        result = shap.TreeExplainer(model)(frame)
        values = result.values[:, :, 1]
        expected = model.predict_proba(frame)[:, 1]
        np.testing.assert_allclose(
            values.sum(axis=1) + result.base_values[:, 1], expected, atol=1e-7
        )
        return values, "uncalibrated probability"
    raise ValueError("Unsupported SHAP estimator")


def explain(artifact, x_train, x_validation, seed):
    prep = artifact["pipeline"][:-1]
    model = artifact["pipeline"].named_steps["model"]
    x_train = build(x_train, artifact["feature_set"])
    x_val = build(x_validation, artifact["feature_set"])
    background = prep.transform(
        x_train.sample(n=min(64, len(x_train)), random_state=seed)
    )
    chosen = x_val.sample(n=min(256, len(x_val)), random_state=seed)
    transformed = prep.transform(chosen)
    values, units = contributions(model, transformed, background)
    first, second = np.array_split(values, 2)
    agreement = float(
        spearmanr(np.abs(first).mean(axis=0), np.abs(second).mean(axis=0)).statistic
    )
    by_feature = []
    for i, name in enumerate(transformed.columns):
        col = values[:, i]
        by_feature.append(
            {
                "feature": name,
                "mean_abs_shap": float(np.abs(col).mean()),
                "p10": float(np.quantile(col, 0.1)),
                "median": float(np.median(col)),
                "p90": float(np.quantile(col, 0.9)),
            }
        )
    by_feature.sort(key=lambda row: -row["mean_abs_shap"])

    score = predict_probability(artifact, x_validation)
    ordered = np.argsort(score, kind="stable")
    rows = ordered[[int(q * (len(ordered) - 1)) for q in (0.1, 0.5, 0.9)]]
    local_values, _ = contributions(model, prep.transform(x_val.iloc[rows]), background)
    examples = []
    for name, i, row in zip(("low", "middle", "high"), rows, local_values, strict=True):
        top = np.argsort(-np.abs(row), kind="stable")[:5]
        examples.append(
            {
                "example": name,
                "calibrated_probability": float(score[i]),
                "contributions": [
                    {"feature": x_val.columns[k], "shap": float(row[k])} for k in top
                ],
            }
        )
    return {
        "sample_rows": len(values),
        "units": units,
        "rank_spearman": agreement,
        "global": by_feature,
        "local": examples,
    }
