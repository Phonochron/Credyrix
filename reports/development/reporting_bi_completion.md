# Reporting and business intelligence completion

**Overall status: PASS WITH DEFERRED MANUAL BROWSER VERIFICATION.**
Phase 6 is accepted at v0.7.0. Reporting and BI exports are verified locally.
The manual Reporting Center browser check is deferred to Phase 7.

The revised release accepts independent formula validation and defers
live Looker Studio creation. Phase 6.1 reverified the 54-test baseline and
executed both reporting notebooks. See the
[verification record](reporting_bi_verification.md) for current evidence.

## Baseline

- Phase 5 baseline: `03ac9196b4647e9e2d2d1606f2c7d808554f10b5`.
- Development branch: `dev/phase-06-reporting-bi`, in a separate worktree.
- GitHub main matched the baseline and its GitHub Actions run was successful.
  A local baseline archive passed 37 unit and dashboard tests and Ruff.
- The separate local synthetic module relocation stayed in the main worktree.

## Reporting and reconciliation

The reporting service reuses the dashboard providers and analytics. The
reporting package owns table definitions, validation, workbook construction,
serialization and checksums. Source mode, scope, observation dates and
attribution are included in every report. UTC generation time and artifact
checksums are recorded separately in a per-run manifest.

The six report types are Executive, Portfolio, Payments, Synthetic, Model and
Governance. The executive workbook includes Executive Summary, Portfolio
Metrics, Customer Segments, Payment Trends, Repayment Transitions, Statistical
Analysis, Synthetic Operations, Model Evaluation, Business Insights, Data
Quality, Metric Dictionary and Report Metadata. Source tables preserve NTD and
synthetic cents as separate units.

Validated portfolio totals were 30,000 labeled clients, 6,636 observed defaults
(22.12%) and 180,000 client-month rows. Segment numerators and denominators
reconcile separately for each dimension. The synthetic population includes
120 loans and 544 schedules. Of 425 source payment records, 414 are in scope
through 2024-09-30. Collection at that cutoff was 75.85%. Frozen internal
model AP was 0.5599, the dummy baseline was 0.2211, and ROC-AUC was 0.7769.
Model outcomes use the historical internal test population. External model
validation remains unavailable.

PostgreSQL and snapshot results matched for the portfolio summary, segment
rows, monthly observations, synthetic metrics and frozen model metrics.
PostgreSQL report tests exercised credit-limit filtering, a zero-label scope,
and a synthetic loan filter. The snapshot includes the published H4 finding.
PostgreSQL uses the analytics engine for all four contrasts.

## Verification

The final suite passed 54 tests: 33 unit, 6 real PostgreSQL integration,
and 15 dashboard tests, with no skips. The locked dependency check and
sync passed with OpenPyXL 3.1.5. Ruff lint and format checks passed.

The workbook reload checks worksheet order, values and formula references.
Python independently computed the authoritative default share and the expected
spreadsheet check, 6,636 / 30,000 = 22.12%. Native Excel recalculation is
unverified for the revised release. CSV exports are deterministic for a
given provider and scope. XLSX comparisons check worksheet values and formulas.
Byte-for-byte XLSX determinism is outside the guarantee.

Both reporting notebooks ran in separate clean Credyrix kernels. The CLI
generated Excel, CSV and JSON outputs, and BI CSV generation succeeded with
snapshot and PostgreSQL. AppTest verified Reporting Center generation and
download controls, including the actual XLSX bytes. The local server health
endpoint responded successfully. The browser access host was unavailable, so
desktop and narrow-screen captures, light/dark visual review, and reduced
motion behavior in the browser remain pending.

## BI and publication

The BI output includes portfolio summary, customer segments, monthly payment
metrics, repayment-status distribution, synthetic metrics and business
insights, plus the metric dictionary and checksum manifest. The Looker Studio
mapping and four-page specification are ready for configuration. Google
account work remains pending. See [manual setup](../../bi/looker_studio/README.md).
No report URL or screenshots are available.

Generated outputs are kept local and excluded by Git. The publication
allowlist covers the reviewed Phase 6 source and documentation. The prior
data and model reference fingerprints remain pinned. Reports include UCI
attribution and CC BY 4.0, and disclose that Credyrix is an educational
demonstration. Home Credit remains suspended. Report artifacts exclude
client-level identifiers, credentials and the local model binary.
The audit matched all 179 allowed paths, verified checksums for 26 local
outputs, and matched the frozen local model against its approved checksum.
Git now preserves LF for the five pinned processed CSVs on Windows.

Phase 7 is ready for separate authorization. Its manual browser checks cover
report generation and actual downloads, desktop and mobile layouts, both
themes, and regression checks for confirmed defects. Live Looker Studio
report creation is optional.
