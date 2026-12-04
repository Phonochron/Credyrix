# Reporting and business intelligence verification

**Release decision: PASS WITH DEFERRED MANUAL BROWSER VERIFICATION.**
The v0.7.0 release is accepted under the final authorization. Local
regression, workbook and BI export checks passed. The focused Reporting
Center browser check is deferred to Phase 7.

## Baseline and automation

Verified `d4c2b92ffc93b9a4b1c072f1017241aca46100d2` on
`dev/phase-06-reporting-bi` in the isolated Phase 6 worktree on 2026-12-02.
The checkout was initially clean. The unrelated synthetic module relocation
remains in the main worktree.

`uv lock --check`, locked offline sync, Ruff lint and Ruff format checks passed.
The test suite passed 54 tests with no skips: 33 unit, 6 real PostgreSQL
integration and 15 dashboard tests. Notebooks 14 and 15 both ran in fresh
Credyrix Jupyter kernels and retained their results. Their outputs contain
no credentials, raw customer rows or model binaries.

The revised-scope run repeated the dependency checks, Ruff and all 54 tests
with no skips. It also checked the original executive workbook's checksum
and formula references, all 180 publication allowlist paths, and the
frozen model fingerprint. The reporting code and dependency files match
the implementation baseline for that run.

For the v0.7.0 release, locked sync, Ruff lint, and formatting checks passed.
The project metadata, lockfile, installed package, and freshly generated
XLSX and BI manifests agree on v0.7.0. The 180-path audit passed again.
The 54-test result remains the revised-scope regression evidence.

## Dashboard

The Streamlit application was started on loopback port 8507 with the local
PostgreSQL provider and responded `ok` to the health check. The browser
connector was unavailable. Windows Computer Use then stopped when selecting
Firefox because it could not enforce browser URL policy for that browser.
No real-browser interactions, tested viewports, light/dark review, or
screenshots were recorded. The planned 1440 × 1000 and 390 × 844 matrix
remains pending, including reduced motion and horizontal overflow.

Separate Reporting Center AppTest interactions exercised these paths:

| Report | Provider | Format |
| --- | --- | --- |
| Executive | Verified snapshot | XLSX |
| Portfolio | PostgreSQL, credit limit 10,000–100,000 NTD | CSV ZIP |
| Payments | Verified snapshot, May–June 2005 | JSON |
| Synthetic | PostgreSQL | XLSX |
| Model | Verified snapshot | CSV ZIP |
| Governance | Verified snapshot | JSON |

Each case exposed two download controls and produced valid artifact bytes
with matching provenance and SHA-256. XLSX reopened successfully, CSV ZIPs
contained CSV members, and JSON included report metadata. AppTest does not
verify browser download or on-screen layout.

Snapshot hid the PostgreSQL-only portfolio filter, and a direct unsupported
filter request was rejected. An unreachable PostgreSQL connection displayed
an error and offered no downloads.

## Workbook and recalculation

Generated a fresh executive XLSX and matched all 12 worksheets and their
data cells to the verified snapshot. Checked table structure, freeze panes,
percentage formats, NTD and synthetic cents, the native Payment Trends
chart, conditional formatting, attribution, and report metadata. The
archive passed integrity checks and contained no external relationships,
VBA or local model binaries. A formula-like text probe remained text.

The independent check divides 6,636 observed defaults by 30,000 labeled
clients, giving 0.2212 (22.12%). The formula reference B11 and the
independently computed result in B8 were checked. Native Excel recalculation
is unverified for the revised release. The workbook also reconciled 180,000 historical monthly
records. Synthetic metrics reconciled to 120 loans, 414 cutoff-eligible
payments out of 425 raw payment records, 75.85% collection and 121 overdue
schedules at the 2024-09-30 cutoff.

## BI exports and publication

Two fresh snapshot runs produced identical content checksums for all seven
CSV artifacts. Execution timestamps remain separate in each manifest.
Checked the report schema, unique keys, resolved mapping fields, source
attribution, denominators and checksum metadata.

| Export | Rows | Grain |
| --- | ---: | --- |
| Portfolio summary | 1 | Dataset profile |
| Customer segments | 6 | Dimension and segment |
| Monthly payment metrics | 6 | Historical month |
| Repayment status distribution | 64 | Month and status code |
| Synthetic lending metrics | 1 | Profile and cutoff |
| Business insights | 8 | Insight ID |
| Metric dictionary | — | Metric and aggregation definition |

Only approved aggregate outputs were prepared. UCI observations and synthetic
lending remain separate. No Google uploads were authorized or performed.
The publication audit passed for all 180 allowlisted paths, including the
existing pinned artifacts. The frozen model binary matched its approved hash.
The [Looker Studio handoff](../../bi/looker_studio/README.md) lists the six
source files, the four required pages, field configuration and reconciliation
targets. A report URL, screenshots and live KPI verification are pending.

Live Looker Studio creation, screenshots and KPI reconciliation are
optional future work. The Chrome attempt returned "The browser access host
is unavailable" before a tab opened. Streamlit responded `ok` on port 8507.
This was an environment limitation. Phase 7 must verify report generation
and download in a real browser, desktop and mobile layouts in light and
dark themes, and regressions for any confirmed defects. These checks have
no recorded pass result. Phase 7 requires separate authorization.
