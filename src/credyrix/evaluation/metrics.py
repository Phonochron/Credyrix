"""Probability and operating-point metrics for binary outcomes."""

import numpy as np
from sklearn.calibration import calibration_curve
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    log_loss,
    precision_score,
    recall_score,
    roc_auc_score,
)


def classification(y, probabilities, threshold):
    flags = np.asarray(probabilities) >= threshold
    tn, fp, fn, tp = confusion_matrix(y, flags, labels=[0, 1]).ravel()
    return {
        "precision": float(precision_score(y, flags, zero_division=0)),
        "recall": float(recall_score(y, flags, zero_division=0)),
        "f1": float(f1_score(y, flags, zero_division=0)),
        "accuracy": float(accuracy_score(y, flags)),
        "flagged_share": float(flags.mean()),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
    }


def probability(y, p):
    return {
        "average_precision": float(average_precision_score(y, p)),
        "roc_auc": float(roc_auc_score(y, p)),
        "brier": float(brier_score_loss(y, p)),
        "log_loss": float(log_loss(y, p, labels=[0, 1])),
    }


def reliability(y, p):
    observed, predicted = calibration_curve(y, p, n_bins=10, strategy="uniform")
    return {"predicted": predicted.tolist(), "observed": observed.tolist()}


def bootstrap(y, p, dummy, samples, seed):
    y, p, dummy = map(np.asarray, (y, p, dummy))
    rng = np.random.default_rng(seed)
    estimates = []
    for _ in range(samples):
        index = rng.integers(len(y), size=len(y))
        if len(np.unique(y[index])) != 2:
            continue
        ap = average_precision_score(y[index], p[index])
        estimates.append(
            (
                ap,
                roc_auc_score(y[index], p[index]),
                ap - average_precision_score(y[index], dummy[index]),
            )
        )
    low, high = np.quantile(estimates, [0.025, 0.975], axis=0)
    return {
        name: [float(a), float(b)]
        for name, a, b in zip(
            ("average_precision", "roc_auc", "ap_gain_vs_dummy"), low, high, strict=True
        )
    }
