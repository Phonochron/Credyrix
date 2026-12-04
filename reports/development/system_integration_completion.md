# System integration completion

**PASS WITH DEFERRED MANUAL BROWSER VERIFICATION.** Phase 7 is accepted at
v0.8.0 under the final authorization. The browser check is deferred to
Phase 8. This is a local release.

## Baseline and integration

The isolated branch `dev/phase-07-integration-testing` starts at
`a58d98d0237f877913e9c51eaf8ec5ef1e102ef8`. Phase 6 was clean and
its lock, lint, formatting and 54-test baseline passed without skips.
The synthetic module relocation in the main worktree was left intact.

Validated the UCI source, approved manifest and five output tables. Applied
the migrations and ran full ETL in a fresh local PostgreSQL database.
The run committed 30,000 clients, 30,000 outcomes, 180,000 monthly rows,
120 synthetic loans, 544 schedules and 425 raw payment records with zero
rejections. The database recorded manifest SHA-256
`26555f7d9836b04e4d413c5805ae03d39f2f7e9b17c3aed767b71f9138925654`.
SQL counts and the dashboard agreed on 30,000 labeled clients, 6,636 defaults,
and a 22.12% rate. PostgreSQL and snapshot matched across seven aggregate scopes.
The 12-sheet report and the BI exports matched the approved manifest and their
payload hashes. The cutoff-eligible synthetic population remained separate.

The frozen model passed fingerprint and configuration validation. The invented
scenario returned 0.040846 probability and six explanation entries. Aggregate
model evaluation remains available with the artifact absent. The model and
evaluation evidence were preserved.

## Defects, failure handling and security

A clean `requirements.txt`-only environment reproduced an import failure
because the local package was not installed. The entrypoint now resolves the
checkout and its `src` directory. Reporting reads the source package version
so the manifest works without installed distribution metadata. The same
Windows runtime-only environment then passed Overview and executive XLSX
generation in AppTest, and the Streamlit process responded on loopback.

Tests exercised missing PostgreSQL configuration, unreachable and unapproved
databases, checksum-protected snapshots, missing and corrupt models,
incompatible model feature metadata, empty scope, unsupported filters,
and failed report generation. The last case removed stale download controls
and allowed a retry. Verified required reads and denied writes using a
transactionally created SELECT-only role. No credential values were printed.

Reviewed connection error sanitization, bound inputs, the fixed SQL clause
list, trusted deserialization, report formula injection controls, generated
artifact handling and the publication policy. pip-audit 2.10.1 reported no
known vulnerabilities for the pinned Windows runtime requirements using its
default PyPI vulnerability service. This is a scoped scan. See
[security notes](../../docs/SECURITY.md).

## Performance

Local Windows build 26300, Python 3.11.9, Streamlit 1.67.0 and PostgreSQL
17.4. These timings are local observations, not hosting guarantees.

| Operation | Median |
| --- | ---: |
| Fresh Streamlit process to HTTP health, three runs | 2,492.1 ms |
| AppTest server-side navigation, three different pages | 367.2 ms |
| Snapshot load | 4.2 ms |
| Cold dashboard DB aggregation, cleared application cache | 4,314.6 ms |
| Warm dashboard DB aggregation, application cache retained | 68.3 ms |
| Warm frozen inference with explanation | 29.4 ms |
| Executive workbook from prepared report tables | 440.7 ms |
| Snapshot BI CSV export and manifest | 16.4 ms |

The first health check under concurrent setup took 9.22 seconds. The three
isolated runs took 4.18, 2.48 and 2.49 seconds. Notebook measurements used
three samples each. Cold aggregation cleared the Streamlit cache only.
AppTest navigation measures server-side rendering and does not include
browser paint, network or actual downloads.

## Regression, CI and publication

The final suite passed 56 tests without skips, including six PostgreSQL
integration cases. Two tests cover incompatible model schema and report
generation recovery. Notebook 16 executed in a fresh Jupyter kernel against
the newly loaded database and trusted local model. The notebook outputs
include aggregate counts and representative timings.

The v0.8.0 release check passed the locked dependency sync, Ruff lint and
format checks, and 12 focused reporting and dashboard tests. The project
metadata, lockfile, installed package, and fresh XLSX and BI manifests all
report v0.8.0. The fresh workbook retained 12 sheets and the independent
22.12% check. Manifest payload hashes matched. The 56-test result above is
the preserved full Phase 7 regression evidence.

CI now starts a disposable PostgreSQL 17 service, initializes separate
development and test databases, runs the public ETL, and executes the full
suite. Local YAML structure and Bash syntax checks passed. The workflow
has not run on GitHub. Windows clean installation, local startup and a
local package wheel build passed. Ubuntu WSL waited for first-run setup, and the
Docker Linux daemon was unavailable. Linux runtime verification is pending.

The publication audit passed for all 186 candidate paths and pinned bytes.
The nine reachable baseline commits contained no restricted artifact paths
or matches for the checked high-confidence private key and token patterns.
No generated files, local credentials, or model binaries are part of the
candidate. The comprehensive publication review remains scheduled for Phase 9.

## Deferred checks and Phase 8

Chrome automation returned "The browser access host is unavailable" before
a tab opened. No real-browser screenshots, theme or viewport checks, or
browser downloads were recorded. Complete the
[manual browser procedure](../../docs/TESTING_GUIDE.md#manual-browser-check-before-public-release)
before public release. Native Excel recalculation remains unverified and
Looker Studio is optional.

[Deployment readiness](../../docs/DEPLOYMENT_READINESS.md) documents the
future Streamlit Community Cloud and Neon configuration, separate database
roles, and the proposed private model distribution mechanism. Phase 8
requires separate authorization. Before public release, verify actual hosted
startup, Linux runtime compatibility, remote GitHub Actions with PostgreSQL,
desktop and mobile browser layouts in light and dark themes, actual report
generation and downloads, frozen model deployment integrity and inference,
hosted PostgreSQL and snapshot parity, and secure deployment configuration.
These deployment checks remain open.
