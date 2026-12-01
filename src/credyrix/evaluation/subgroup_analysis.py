"""Exploratory uncertainty and calibration checks by subgroup."""

import numpy as np
import pandas as pd
from statsmodels.stats.proportion import proportion_confint

from credyrix.evaluation.metrics import classification


def audit(demographics, y, p, threshold):
    age = pd.cut(
        demographics.age_years,
        [0, 29, 49, np.inf],
        labels=["under_30", "30_49", "50_plus"],
    )
    groups = {"age": age, "source_sex_code": demographics.sex_code.astype("string")}
    y, p = np.asarray(y), np.asarray(p)
    rows = []
    for dimension, grouping in groups.items():
        grouping = grouping.astype("string").fillna("missing")
        for name in sorted(grouping.unique()):
            mask = grouping.eq(name).to_numpy(dtype=bool)
            actual, scores = y[mask], p[mask]
            n, positive = len(actual), int(actual.sum())
            negative = n - positive
            row = {
                "dimension": dimension,
                "group": name,
                "rows": n,
                "positive": positive,
            }
            if n < 100 or min(positive, negative) < 20:
                rows.append({**row, "status": "insufficient"})
                continue
            c = classification(actual, scores, threshold)
            low, high = proportion_confint(c["tp"], positive, method="wilson")
            fpr_low, fpr_high = proportion_confint(c["fp"], negative, method="wilson")
            rows.append(
                {
                    **row,
                    "status": "estimated",
                    "prevalence": float(actual.mean()),
                    "tpr": c["recall"],
                    "tpr_ci": [float(low), float(high)],
                    "fpr": c["fp"] / negative,
                    "fpr_ci": [float(fpr_low), float(fpr_high)],
                    "precision": c["precision"] if c["tp"] + c["fp"] else None,
                    "mean_prediction": float(scores.mean()),
                    "brier": float(np.mean((actual - scores) ** 2)),
                }
            )
    return rows
