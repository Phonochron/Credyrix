# Frozen internal model evaluation

See [protocol](EXPERIMENT_PROTOCOL.md) and [model card](MODEL_CARD.md).
All results describe the UCI educational retrospective sample.

| Experiment | Feature set | Selected preset | Mean 5-fold train AP | Validation AP |
|---|---|---|---:|---:|
| E00 Dummy | A | Prior | 0.2212 | 0.2211 |
| E01 Logistic | A | C=0.3 | 0.5011 | 0.5265 |
| E02 Logistic | B | C=0.3 | 0.5058 | 0.5374 |
| E03 Forest | A | Depth 10 | 0.5554 | 0.5661 |
| E04 Forest | B | Depth 10 | 0.5568 | 0.5675 |
| E05 XGBoost | A | Depth 5 | 0.5538 | 0.5711 |
| E06 XGBoost | B | Depth 3 | 0.5553 | 0.5697 |

B improved validation AP for logistic and forest. It did not improve XGBoost
validation AP. The fixed rule selected E05 on the development set. On validation,
Brier/log loss were 0.13215/0.42446 uncalibrated, 0.13253/0.42645 sigmoid,
and 0.13237/0.42503 isotonic. Both fitted maps used out-of-fold train predictions
and neither improved validation Brier, so the original probabilities were kept.

| Metric | Frozen E05 | Dummy prior |
|---|---:|---:|
| Average precision | 0.5599 | 0.2211 |
| ROC-AUC | 0.7769 | 0.5000 |
| Brier | 0.1347 | 0.1722 |
| Log loss | 0.4298 | 0.5283 |
| Precision | 0.4756 | 0.0000 |
| Recall | 0.6060 | 0.0000 |
| F1 | 0.5329 | 0.0000 |
| Accuracy | 0.7651 | 0.7789 |
| Flagged share | 28.18% | 0% |

The fixed holdout has 4,500 clients and 995 positive labels.
E05 at 0.23 had TN=2,840, FP=665, FN=392, TP=603. Dummy at 0.50
flagged nobody. Paired percentile bootstrap intervals (300 draws):
AP 0.5287-0.5968; ROC-AUC 0.7622-0.7923; AP gain over Dummy
0.3106-0.3682. These intervals quantify resampling variability within
the observed holdout, not transfer to a new population. Accuracy alone
favors the majority baseline in this comparison despite its zero recall.
KS and hypothetical costs were omitted.

## Explanations and exploratory audit

TreeSHAP additivity verified against base log-odds on 256 seeded validation
rows. Mean absolute contribution was highest for September repayment status
(0.523 log-odds), then credit limit (0.166). Rank agreement across two sample
halves was Spearman 0.982. Signed percentiles and anonymous low, middle and
high exemplars are in notebook 12.

| Subgroup | N | Observed default | TPR (Wilson 95% CI) | FPR (Wilson 95% CI) | Precision | Mean estimate |
|---|---:|---:|---:|---:|---:|---:|
| Age <30 | 1,457 | 22.03% | 66.67% (61.34-71.60) | 21.65% (19.36-24.14) | 46.52% | 23.60% |
| Age 30-49 | 2,621 | 21.67% | 57.57% (53.47-61.57) | 17.24% (15.67-18.94) | 48.02% | 20.57% |
| Age >=50 | 422 | 25.12% | 58.49% (48.97-67.41) | 20.57% (16.48-25.37) | 48.82% | 23.12% |
| Source sex code 1 | 1,796 | 23.94% | 62.09% (57.42-66.55) | 21.74% (19.64-24.01) | 47.34% | 22.88% |
| Source sex code 2 | 2,704 | 20.89% | 59.47% (55.37-63.44) | 17.20% (15.66-18.86) | 47.73% | 21.07% |

All displayed groups meet at least 100 rows and 20 positives and negatives.
The evaluator retains subgroup Brier scores. Differences are unadjusted
and exploratory, without a causal fairness conclusion or subgroup thresholds.
Reliability curves, error counts and threshold trade-offs appear in notebook 11.
