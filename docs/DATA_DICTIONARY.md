# Database data dictionary

See the [UCI card](UCI_DATASET_CARD.md) for source mappings, attribution and limitations,
and the [database schema](DATABASE_SCHEMA.md) for relationships.

| Core relation | Fields and meaning |
|---|---|
| uci_clients | client_id (integer, source identifier); credit_limit_ntd (bigint); sex_code, education_code, marriage_code and age_years (smallint). Preserve observed source codes. |
| uci_outcomes | client_id (integer, PK and FK); default_payment_next_month (smallint, 0 or 1). For labels only. |
| uci_monthly_history | client_id (integer, FK); month (date, first day); repayment_status_code (smallint); signed bill_ntd and nonnegative paid_ntd (bigint). PK is client_id and month. |
| synthetic_loans | loan_id (integer); originated (date); principal_cents (bigint); installments (smallint); dataset_origin (text, original_synthetic). |
| synthetic_schedules | loan_id (integer, FK) and number (smallint) form the PK; due (date); due_cents (bigint); dataset_origin (text). |
| synthetic_payments | loan_id and number (composite PK and FK); paid_on (date); paid_cents (bigint); dataset_origin (text). |

Staging keeps the client label with the six projected client fields and sends
history values through the separate monthly file. The 18 wide history columns
are verified against that file before loading. The ETL requires exactly six
monthly rows per UCI client. Synthetic schedules sum to principal, use 30-day
increments, and have at most one full payment per schedule.
