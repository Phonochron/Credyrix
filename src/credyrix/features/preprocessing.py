"""Fit learned transforms only inside scikit-learn model pipelines."""

from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def pipeline(estimator, scale=False):
    steps = [
        (
            "impute",
            SimpleImputer(strategy="median", keep_empty_features=True).set_output(
                transform="pandas"
            ),
        )
    ]
    if scale:
        steps.append(("scale", StandardScaler().set_output(transform="pandas")))
    steps.append(("model", estimator))
    return Pipeline(steps)
