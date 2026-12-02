# Looker Studio setup

The aggregate exports and four-page specification are ready for local review.
A live Google report is an optional future enhancement. The instructions
below apply when an authorized account is available.

1. From the Phase 6 worktree, run `uv run python -m scripts.export_bi_data --source snapshot`.
   Open the output directory printed by the command. Review `manifest.json`
   and `metric_dictionary.csv` locally before uploading.
2. In an authorized Google account, create a dedicated Google Sheet. Use
   **File > Import > Upload > Insert new sheet(s)** for each of these six
   approved CSVs. Rename each tab to match the file stem.

   - `portfolio_summary.csv`
   - `customer_segments.csv`
   - `monthly_payment_metrics.csv`
   - `repayment_status_distribution.csv`
   - `synthetic_lending_metrics.csv`
   - `business_insights.csv`

   Treat `month` and `as_of` as Date, `dimension`, `segment`, `profile`,
   `id`, and `repayment_status_code` as dimensions, and counts and amounts
   as Number. Keep NTD and synthetic cents separate. Use Percent for rates.
3. In Looker Studio, select **Create > Report**. In **Add data**, select
   **Google Sheets**, then select the spreadsheet and one worksheet. Repeat for
   the remaining worksheets. Use the first row as headers. Add each connector
   as its own data source. Keep `business_insights` as reference text.
4. Configure each page using [dashboard specification](dashboard_spec.md) and
   [metric mapping](metric_mapping.csv). Use separate data sources for different
   grains. Apply the historical date control only to payment charts.
5. Confirm 30,000 labeled clients, 6,636 observed defaults, 22.12% default rate,
   and 180,000 month records for the historical UCI population. At the
   synthetic cutoff of 2024-09-30, confirm 120 loans, 414 cutoff-eligible
   payments, 75.85% collection and 121 overdue schedules. The source contains
   425 payment records before cutoff filtering.
6. Capture desktop evidence, record the report URL, and review sharing settings.
   Provide the URL and captures for the Phase 6 verification record.

See Google's [CSV import guide](https://support.google.com/docs/answer/40608)
and [Google Sheets connector guide](https://docs.cloud.google.com/data-studio/connect-to-google-sheets).
