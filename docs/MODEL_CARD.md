# UCI credit risk model card

**Model:** E05, XGBoost depth 5, 120 trees, learning rate 0.05, Feature
Set A. Its inputs are 19 historical financial and repayment fields. Numeric
medians are fitted within training data. The pipeline returns a next-month
default probability for educational exploration of the UCI snapshot.

**Intended use:** Offline model evaluation, credit analytics education,
and comparison of modeling choices. Unsupported uses include automatic
credit decisions, underwriting thresholds, regulation or fairness claims,
live scores, and inference about current Indonesian borrowers. No approval
or rejection decision is returned by the interface.

## Provenance and training

I-Cheng Yeh, *Default of Credit Card Clients* (2009), [UCI DOI
10.24432/C55S3H](https://doi.org/10.24432/C55S3H), [CC BY
4.0](https://creativecommons.org/licenses/by/4.0/). Credyrix pivots and
transforms historical records and fits an educational model. The
[dataset card](UCI_DATASET_CARD.md) documents April-September 2005 in Taiwan.
Training uses only the verified UCI PostgreSQL extraction, with 21,000 train,
4,500 validation and 4,500 internal test clients. Synthetic data and
restricted research are out of scope. Phase 3 already explored the overall
labeled population, so this is not external, prospective or untouched
population validation.

See the [frozen protocol](EXPERIMENT_PROTOCOL.md) and
[feature catalog](FEATURE_CATALOG.md) for model selection and timing.
Five-fold CV fitted all learned preprocessing within each training fold.
Between uncalibrated, sigmoid and isotonic, the uncalibrated candidate had
the lowest validation Brier score. The experimental threshold of 0.23
maximized validation F1 on the frozen grid.

## Evidence and limitations

Internal test AP **0.5599**, ROC-AUC **0.7769**, Brier **0.1347**,
precision **0.4756**, recall **0.6060** and accuracy **0.7651**.
Dummy AP was 0.2211; its accuracy was 0.7789 at 0.50 with zero positive
flags. See [evaluation](MODEL_EVALUATION.md) for uncertainty and trade-offs.
At the same threshold, observed test FPR was 21.74% in source sex code 1
and 17.20% in code 2. The exploratory subgroup metrics do not establish
discrimination, fairness or subgroup-specific decision rules. Excluding
demographics does not eliminate correlated proxies.

The source lacks operational decision timestamps and prospective follow-up.
There is one historical cohort, with unknown sampling and portfolio drift.
Probability reliability and subgroup behavior can change with prevalence
or geography. SHAP indicates model associations in base log-odds, not
effects of interventions or explanations of how anyone should be treated.

## Reproduce safely

Use the approved local database and the project uv lock. Run
`scripts/run_model_experiments.py`, then `scripts/evaluate_model.py`, and
finally `scripts/execute_model_notebooks.py` using `uv run python`.
The trusted local joblib file is excluded from Git. Loading an untrusted
joblib can execute code. Keep the freeze JSON and verified model artifact
together and use the same locked dependencies. An isolated new worktree
is needed to retrain. Existing freeze and test artifacts are protected from
normal CLI overwrites. Inference accepts only the raw 19-column financial
schema and rejects unexpected fields.
