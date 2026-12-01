"""Prior-only statistical baseline."""

from sklearn.dummy import DummyClassifier


def prior_classifier():
    return DummyClassifier(strategy="prior")
