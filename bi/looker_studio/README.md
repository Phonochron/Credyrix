# Looker Studio setup

The aggregate exports and four-page specification are ready for local review.
An actual Google report must be created and checked in an authorized account.

1. Run the export command in [BI integration](../../docs/BI_INTEGRATION.md).
2. Review the aggregate CSVs and manifest. In Google Sheets, create a dedicated
   spreadsheet. Import each of the six data CSVs as a separate tab. Keep date
   columns typed as dates, amounts as numeric, and identifiers as dimensions.
3. In Looker Studio, select **Create > Report**. In **Add data**, select
   **Google Sheets**, then select the spreadsheet and one worksheet. Repeat for
   the remaining worksheets. Use the first row as headers.
4. Configure each page using [dashboard specification](dashboard_spec.md) and
   [metric mapping](metric_mapping.csv). Use separate data sources for different
   grains. Apply the historical date control only to payment charts.
5. Confirm 30,000 labeled clients, 6,636 observed defaults, 22.12% default rate,
   180,000 month records, 120 synthetic loans, and 414 cutoff-eligible payments
   for the unfiltered approved run. Compare against its manifest and CSVs.
6. Capture desktop evidence, record the report URL, and review sharing settings.
   Provide the URL and captures for the Phase 6 verification record.

See [Google's Google Sheets connector guide](https://docs.cloud.google.com/data-studio/connect-to-google-sheets).
