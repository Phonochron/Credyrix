"""Compare probability calibration using development data only."""

import numpy as np
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression

from credyrix.evaluation.metrics import probability, reliability


def apply(method, calibrator, values):
    values = np.asarray(values)
    if method == "uncalibrated":
        return values
    if method == "sigmoid":
        return calibrator.predict_proba(values.reshape(-1, 1))[:, 1]
    if method == "isotonic":
        return calibrator.predict(values)
    raise ValueError("Unrecognized calibration method")


def select(y_train, out_of_fold, y_validation, validation):
    sigmoid = LogisticRegression(C=100).fit(
        np.asarray(out_of_fold).reshape(-1, 1), y_train
    )
    isotonic = IsotonicRegression(out_of_bounds="clip").fit(out_of_fold, y_train)
    candidates = {"uncalibrated": None, "sigmoid": sigmoid, "isotonic": isotonic}
    comparison = {}
    for method, estimator in candidates.items():
        calibrated = apply(method, estimator, validation)
        comparison[method] = {
            **probability(y_validation, calibrated),
            "reliability": reliability(y_validation, calibrated),
        }
    method = min(comparison, key=lambda name: comparison[name]["brier"])
    return method, candidates[method], comparison
