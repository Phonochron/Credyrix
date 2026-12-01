# UCI feature catalog

Source: I-Cheng Yeh, Default of Credit Card Clients (2009), [UCI data
description](https://archive.ics.uci.edu/dataset/350/defaultofcreditcardclients),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credyrix pivots
six real monthly observations and computes historical derivatives.

| Feature or family | Source and formula | Type and availability | Missing and leakage policy |
|---|---|---|---|
| credit_limit_ntd | core.uci_clients.credit_limit_ntd, exact | numeric NTD, documented historical input | Require positive if present; median fit in training. No future limit changes assumed. |
| repayment_status_YYYY-MM (six) | Exact core.uci_monthly_history.repayment_status_code | numeric code, April-September 2005 | Preserve -2 and 0 as observed undescribed codes, not labeled delinquency. Train median only for absent values. |
| bill_ntd_YYYY-MM (six) | Exact monthly signed bill_ntd | numeric NTD, April-September 2005 | Negative credits retained. Absent values imputed using training only. |
| paid_ntd_YYYY-MM (six) | Exact monthly paid_ntd | numeric NTD, April-September 2005 | Nonnegative when present. Absent values use train median. No transaction allocation inferred. |
| positive_status_share, max_positive_delay | Count observed positive statuses / known status count, and max positive code (0 if known statuses have none) | numeric proportion/code, same history | Undefined for no known status; 9 is an open-ended source category. |
| consecutive_positive | Indicator of an adjacent pair of positive codes | numeric binary, same history | Undefined if no adjacent pair is known. |
| mean_bill_ntd, max_bill_ntd, bill_sd_ntd | Available signed bills mean, max, population SD | numeric NTD, same history | No clip. Absent history yields missing. |
| mean_paid_ntd, payment_frequency | Observed payment mean and positive-payment count / known payment count | numeric NTD/proportion, same history | Undefined with no eligible inputs. |
| mean_utilization_proxy | Mean signed bill divided by the positive credit limit | numeric ratio, same history | Undefined limit or bills yield missing. Not balance utilization. |
| mean_lagged_paid_bill_proxy | Mean of paid(t) / positive bill(t-1), with both recorded | numeric ratio, May-September paired with April-August bills | Nonpositive prior bills and missing pairs are excluded. Undefined if no pair. Not a ledger settlement ratio. |

Feature Set A has 19 exact financial/history columns. B adds 10 row-local
columns. Both exclude client_id, the outcome, sex, age, education and
marriage. Historical availability is inferred from the UCI data dictionary
without an operational event timestamp. All derived columns use only the
six fixed input periods and no peer statistics or labels. Demographics
are stored separately for exploratory auditing.
