# Credit risk modeling completion

**Status: PASS for the public UCI profile at v0.5.0.**
Branch `dev/phase-04-credit-risk-modeling` starts at approved commit
`083c6e7`. Phase 3 baseline uv lock and sync, Ruff lint and format,
and all 20 tests passed. PostgreSQL 17.4 was at migration
`0004_business_analytics`. The modeling reads used a local read-only
transaction. Previous worktrees and the suspended research were preserved.

## Population and split

The manifest SHA-256 was
`26555f7d9836b04e4d413c5805ae03d39f2f7e9b17c3aed767b71f9138925654`.
The database matched the pinned UCI source field by field, with 30,000
clients, 6,636 positives, 23,364 negatives and 180,000 monthly rows.
Identifiers and labels were kept out of predictors. Demographics were
kept separately for audit. Synthetic data did not enter extraction,
training, validation or evaluation.

| Split | Rows | Positive | Negative |
|---|---:|---:|---:|
| Train | 21,000 | 4,646 | 16,354 |
| Validation | 4,500 | 995 | 3,505 |
| Internal test | 4,500 | 995 | 3,505 |

Seed 42 and sorted identifiers produce the same split fingerprints when
recomputed. The groups are disjoint and cover the eligible population.
Fingerprints appear in the [aggregate validation record](../model/uci_internal_validation.json);
memberships are omitted. Feature Set A has 19 financial/history fields.
Feature Set B adds 10 historical calculations. The training matrices had
0 and 1,003 missing cells before imputation respectively. Missing ratio
values reflect eligibility rules. Learned median imputation and logistic
scaling are fitted only inside training pipelines and CV folds.

## Development and freeze

All seven planned experiments completed using five stratified training folds
and bounded presets. The protocol was written and hashed before training.
No reselection followed holdout evaluation. The [evaluation table](../../docs/MODEL_EVALUATION.md)
records every candidate. Feature Set B increased validation AP for logistic
(0.5265 to 0.5374) and forest (0.5661 to 0.5675); XGBoost A was higher
than B (0.5711 versus 0.5697). The fixed complexity and AP rule selected
**E05, XGBoost depth 5, Feature Set A**.

Validation Brier was 0.13215 for uncalibrated E05 versus 0.13253 and
0.13237 for sigmoid and isotonic maps fitted on train out-of-fold
predictions. Native probabilities won. A cutoff of 0.23 maximized
validation F1 (0.5483) over the frozen grid. The model, calibration
choice, feature schema and threshold were hashed before final test.

Seven experiment timings totaled about 32.5 seconds on this Windows
CPU run, excluding final selection refits, calibration and evaluation.
Forest E04 took 13.96 seconds; XGBoost E05 took 2.26 seconds. Both tree
families used two threads. These timings are local observations.

## Test, explanation and model risk

The one frozen 4,500-row internal holdout yielded AP **0.5599**
(95% bootstrap CI 0.5287-0.5968), ROC-AUC **0.7769**
(0.7622-0.7923), Brier **0.1347** and log loss **0.4298**.
Dummy AP was 0.2211 and paired AP improvement was 0.3106-0.3682 at 95%.
Precision 0.4756, recall 0.6060, F1 0.5329, accuracy 0.7651.
At 0.23, counts were 2,840 TN, 665 FP, 392 FN and 603 TP.
Dummy had higher accuracy (0.7789) with zero flags at 0.50.

TreeSHAP additivity passed on a seeded development sample of 256.
September repayment status and credit limit ranked first and second.
The mean-absolute ranking had Spearman agreement 0.982 across sample
halves. Signed distributions and de-identified examples are in notebook 12.
Exploratory age and source-sex audits retained Wilson intervals and group
calibration. FPR was 21.74% for source sex code 1 and 17.20% for code 2
at the shared threshold. This does not establish a causal fairness conclusion.
The [model card](../../docs/MODEL_CARD.md) explains risks and intended use.

## Local artifacts and verification

- `artifacts/experiments/model_freeze.json` stores schema, split, run
  settings, package versions, configuration hashes and the approved profile.
  `validation_results.json` stores per-preset fold scores, validation metrics,
  timing, calibration and thresholds.
- `artifacts/models/uci_phase04.joblib` is the 94,071-byte trusted local
  artifact. SHA-256 is
  `a34fc4fe1dcc67523391a80c44646a590df84a4b738f62830f057ea0a3d12ccc`.
  The test evaluation and explanations are split across two aggregate JSON
  files in `artifacts/metrics/`. Five figures were generated locally.
- Reloaded inference and a separate repeat fit of the selected
  specification gave maximum absolute probability difference 0 on the
  respective test and validation checks. Tolerance was 1e-10 in the same
  locked environment; cross-host binary identity is not claimed.
- All five notebooks 08 through 12 executed from clean kernels. They read
  pinned evidence without retraining or reselection. Windows Jupyter emitted
  its local event-loop and TCP warnings.
- Final uv lock and locked sync, Ruff lint and format, 23 unit tests and
  3 PostgreSQL integration tests passed. Release checks pin notebook and
  aggregate report hashes, compare source bytes with Phase 3, and exclude
  training artifacts, secrets and restricted research from the Git tree.
  UCI attribution is included.

No blockers remain for Phase 4. Ready for Phase 5 review with separate
authorization. The dataset is a historical Taiwan sample, not a prospective
or external validation cohort. The model is for education, not lending
decisions. No dashboard, remote push or merge belongs to this phase.
