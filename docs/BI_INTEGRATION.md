# BI integration

Generate CSVs through `uv run python -m scripts.export_bi_data --source snapshot`.
Each manifest declares the source and scope. Use one export run per BI report.
Do not append snapshots or blend client, client-month, and independent synthetic
loan scopes. The included metric dictionary defines rates and their denominator.

| Export | Grain and key | Dimensions and measures |
| --- | --- | --- |
| portfolio_summary | One UCI population, profile | Whole-scope counts and NTD credit-limit distributions. Use as one row. |
| customer_segments | One UCI dimension and segment | Choose one dimension. Sum counts within it, then divide outcomes by labeled clients. Never sum medians or confidence limits. |
| monthly_payment_metrics | One UCI historical month | Month-start date, client-month counts, NTD amounts and proxies. Compute status rate as SUM(positive_status_rows)/SUM(known_status). |
| repayment_status_distribution | UCI month and status code | Sum client-month rows over selected months and codes. Status codes are dimensions. |
| synthetic_lending_metrics | One synthetic profile and cutoff | Loan and schedule counts. Amounts are synthetic cents. Collection is credited_due_cents/due_cents. |
| business_insights | One evidence item ID | Profile, population, method and narrative. Select by profile and keep as text. |

UCI observations cover April through September 2005. Snapshot capture and
generation dates are provenance metadata. Synthetic metrics use 2024-09-30 as
their cutoff. The 425 source payment records include 414 cutoff-eligible
records. Empty measures mean unavailable or undefined. Keep them as null in
BI, especially for a zero denominator. Every run identifies the verified source
version and credits I-Cheng Yeh and CC BY 4.0. See [data licenses](DATA_LICENSES.md).

See the [Looker Studio setup](../bi/looker_studio/README.md) for optional
future account setup. The portfolio release includes the validated aggregate
exports and configuration guide. Creating and verifying a live report
requires separate authorization.
