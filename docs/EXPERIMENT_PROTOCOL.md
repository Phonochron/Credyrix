# Frozen Phase 4 experiment protocol

Profile: uci_public_demo only. Predict the UCI binary next-month default
outcome after the September 2005 historical window. This is a retrospective
Taiwan credit card sample. No exact point-in-time operational cutoff or
event-date field is available. Use only the documented April-September
financial and repayment fields. See FEATURE_CATALOG.md. Exclude identifiers,
all demographic inputs, target-derived variables, and synthetic data.

Phase 3 explored all labels, so this holdout is internal and is not an
untouched external or prospective evaluation population. No full-population
observed association is used to tune predictors, model ranges or thresholds.

## Split and candidate selection

Sort clients by ID. Stratify 70/15/15 with seed 42. First split 15% test,
then split 15/85 of the remaining clients into validation. Freeze fingerprints
of sorted IDs, never write memberships. Stratified shuffled five-fold
training CV uses seed 42. Fit median imputation and logistic standardization
within each training fold. No class weighting, resampling or SMOTE.

| Experiment | Model | Feature set | Bounded presets |
|---|---|---|---|
| E00 | Dummy prior | A | Prior |
| E01 | Logistic regression | A | C=0.3 or 1 |
| E02 | Logistic regression | B | C=0.3 or 1 |
| E03 | Random forest | A | 100 trees, max depth 6 or 10, min leaf 30 |
| E04 | Random forest | B | Same |
| E05 | XGBoost | A | 120 trees, depth 3 or 5, learning rate 0.05 |
| E06 | XGBoost | B | Same |

Pick each experiment's preset by mean CV average precision (AP); exact
ties keep the first listed preset. Fit that preset on all train data and
report validation metrics. Select the highest-validation-AP non-dummy
candidate; among candidates within 0.002 AP of the best, prefer logistic,
then random forest, then XGBoost, then the higher validation AP, then the
fixed experiment order. AP is the step-weighted precision-recall summary,
not trapezoidal PR area.

## Calibration, threshold and final test

Refit only the selected training pipeline. Fit a sigmoid and an isotonic
calibrator on its five-fold out-of-fold training probabilities. Score them
and the uncalibrated candidate on independent validation observations. Choose
lowest validation Brier score, breaking exact ties by simpler method in the
order uncalibrated, sigmoid, isotonic. Report log loss and reliability too.
Choose the validation threshold giving maximum F1 over 0.05 to 0.95 in
0.01 increments, preferring a higher threshold in ties. The threshold
illustrates flagging, not an underwriting decision. Serialize and hash
the fitted pipeline, calibrator and threshold before test evaluation.

Evaluate once on the fixed test split with the frozen artifact. Compare a
train-prior Dummy at threshold 0.50 and report AP, ROC-AUC, Brier, log loss,
precision, recall, F1, accuracy, confusion counts and reliability.
Use 300 seed-42 paired bootstrap resamples for percentile intervals on
test AP, ROC-AUC and AP improvement over Dummy. No adjustment of the model
after test evaluation is permitted under this protocol.

## Explanation, subgroup and artifacts

Use seeded validation subsets for global SHAP, compare rankings on two
subsets, and illustrate low/median/high validation scores by contributions
without IDs or raw client rows. Explain the raw base estimator, including
its output scale and the distinction from a calibrated probability.
Audit test sex codes and age bands (<30, 30-49, >=50) with at least 100
clients and 20 positive and negative labels. Publish Wilson intervals for
TPR and FPR and group calibration summaries with the same threshold.
No subgroup thresholds. Demographic exclusion does not remove proxy effects.

Record source and protocol hashes, split fingerprints, training and selection
outputs, package versions, model hash, calibration, threshold, and aggregated
evaluation/explanations. Keep joblib artifacts local and load only trusted
artifacts with the same environment. No raw individual predictions or split
memberships are published. Runtime observations and binary serialization
hashes are not cross-host reproducibility targets. Probability comparison
tolerance on the same environment is absolute 1e-10.

Protocol deviations: none at freeze.
