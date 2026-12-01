# UCI dataset card

## Identity and acquisition

Default of Credit Card Clients, UCI dataset 350, I-Cheng Yeh (2009), DOI [10.24432/C55S3H](https://doi.org/10.24432/C55S3H). The [official listing](https://archive.ics.uci.edu/dataset/350/defaultofcreditcardclients) confirms CC BY 4.0. See the [attribution notice](DATA_LICENSES.md).

Credyrix downloaded the [UCI machine-readable CSV](https://archive.ics.uci.edu/static/public/350/data.csv) on 2026-12-01 (Asia/Jakarta) into `data/raw/uci_public_demo/credit_cards.csv`. It is 2,897,080 bytes. SHA-256 is `45bcf4df62ff2e237a74eb155cabfb4bbbc171219a0637daef44fdad07503dd0`. The adapter verifies the pinned hash before parsing. UCI also lists an XLS edition; the pipeline uses the CSV's exact `ID,X1,...,X23,Y` schema.

## Schema and semantics

| Source | Purpose |
|---|---|
| ID | Positive unique client identifier scoped to this dataset |
| X1 | Credit limit in New Taiwan dollars (NTD) |
| X2 to X5 | Sex, education and marriage codes, and age in years |
| X6 to X11 | Repayment status codes from September back to April 2005 |
| X12 to X17 | Monthly bill statement amounts in NTD in the same order |
| X18 to X23 | Monthly amounts paid in NTD in the same order |
| Y | Next-month default payment, 1 yes and 0 no, per [UCI metadata](https://archive-beta.ics.uci.edu/dataset/350/default%2Bof%2Bcredit%2Bcard%2Bclients) |

The source has 30,000 rows and 25 columns including the identifier and outcome. Nulls were absent in this snapshot. Codes that lack precise definitions in the short source description are preserved. Signed bill values are preserved. Monthly history has a composite key of client ID and month, contains 180,000 rows and excludes the outcome. Neither actual transaction dates nor per-payment events are supplied.

The sample describes Taiwanese credit cards in 2005. Representativeness for current populations, loan products, jurisdictions, or deployment is unestablished. Age, sex and household-related codes require separate suitability review before future predictive work.
