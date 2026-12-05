# Cloud deployment completion

**PRIVATE STAGING ACCEPTED WITH LIMITATIONS.** The owner selected
https://credyrix-main.streamlit.app. The owner subsequently supplied a hosted
verification screenshot showing the v0.9.0 release checkout. The owner
explicitly waived separate verification of the
configured Streamlit branch. Repository, model release and application remain
private. The dated updates below preserve historical evidence.

## Current acceptance review — 2026-12-05

The owner-supplied hosted screenshot shows checkout
`4175ddcdf3edc11a1299718f43ff8148bab56839`, matching the v0.9.0 release
commit pushed to GitHub. It shows Python 3.11.18, passing runtime role, TLS
and client-table permission checks, and model probabilities 0.0408461243 and
0.6340423822, both passing the reference comparison. The database check took
3,157 ms for one connection; this is not a page-load benchmark. GitHub Actions
run 47483902356 passed, including PostgreSQL tests and Linux Streamlit startup.
The hosted checkout check identifies Git HEAD and does not independently prove
the configured branch or that every running process reloaded the checkout.

For the v0.9.0 release candidate, Ruff lint and formatting passed, 71
non-integration tests passed, and the three real Neon read-only integration
tests passed when run individually. An initial combined integration run was
interrupted after taking unusually long; a subsequent simple connection and
the isolated tests succeeded. The 196-path private-staging publication-policy
candidate passed its path and pinned-hash check. No public release is approved.

An owner-supplied screenshot of the running Streamlit deployment reports
checkout `3ad9466c3e6471d31fa66a6b0ee1ece260715b55`, Python 3.11.18, passing
runtime-role/TLS/client-table checks and both reference predictions. The
checkout SHA matched the observed `origin/main` SHA, and GitHub Actions run
47482045075 completed successfully. GitHub repository visibility was private.
The screenshot does not itself identify the configured Streamlit branch; a
matching checkout does not alone prove that branch configuration.

The owner subsequently reported approximately 3–5 seconds for the requested
post-idle check; this is an informal observation, not an instrumented timing.
The supplied deployment-information screenshot did not show the branch or
commit hash, so neither is confirmed by that screenshot. It reported `uv.lock`
as the dependency source and a server on port 8501; these are owner-supplied
observations rather than independent inspection of the hosted process.
The on-demand check now attempts to display the local Git checkout HEAD when
Git metadata and the executable are available; unavailable metadata is reported
as such. A checkout hash by itself does not verify that every running process
has reloaded the checkout or that the branch is correct.

A limited pattern scan of `git log --all -p` found no GitHub token or private
key patterns. Database URL patterns appeared in two files containing example
and test values. This scan does not cover binary content, inaccessible refs,
all credential formats, or permissions and licenses; it is not a complete
publication or incident audit. GitHub repository visibility was confirmed
private. No claim is made that previously exposed credentials were rotated.

| Area | Evidence and status |
| --- | --- |
| Private staging | Owner-selected `https://credyrix-main.streamlit.app`; owner footage shows authenticated use. The checkout SHA was shown by the app and matched `origin/main`; the configured branch and current sharing settings have not been independently checked. |
| Database and snapshot | Neon `neondb`, PostgreSQL 18.7, client TLS, runtime-role privilege inspection, and seven-group snapshot parity passed. The owner confirmed Connected data works after the TLS fix. |
| Hosted model | Owner screenshot shows Python 3.11.18 and both reference probabilities matching within 1e-6. |
| Reports | Owner downloaded all six report types as XLSX, CSV ZIP and JSON. All read successfully; XLSX manifests matched. CSV/JSON manifests were not supplied. |
| Layout | Owner supplied desktop and mobile recordings and confirmed mobile/theme checks. Not every page and interaction was independently checked at every viewport. |
| CI | GitHub Actions run 47483902356 for v0.9.0 commit `4175ddc` passed. |
| Usage and performance | Owner's Neon screenshots show Free plan and 0.73 CU-hours since December 1; owner reports 2–4 seconds to load. Exact cold/warm and post-idle timings are not available. |
| Security and publication | Runtime checks cover required relations and audit columns. A 196-path candidate passed path/hash policy checks; this is not a full history, secret, content or license audit. The private model must remain private. |

**Release decision:** the owner waived configured-branch verification; the
checkout SHA matched `origin/main` before the release commit. Security and
publication checks were performed for private staging, with the limited scan,
excluded path and remaining scope described below. This is not approval to
publish the repository, app or private model. Post-idle timing is owner-reported,
not instrumented. The release checkout was subsequently observed in the hosted
diagnostic, as recorded above.

The development-container command previously disabled Streamlit CORS and XSRF
protections; this local change removes those flags. It has not been deployed or
tested in a running development container. The reviewed hosted verification
service and its test were added to the path allowlist. The development-container
configuration remains excluded from the public candidate: its setup executes
package upgrades and unpinned installation, requiring separate review.
The updated 196-path candidate passed `check_publication`; a limited current
tracked-file scan for common GitHub token, private-key and credentialed
PostgreSQL URL patterns found only the documented template and test fixtures.
It did not scan Git history and is not a comprehensive secret scan. Local
Ruff lint and format checks passed; 70 non-integration tests passed, with six
integration tests deselected rather than counted as passing.

The following entries are historical observations. When they differ from the
current review above, the current review takes precedence.

## Verification update — 2026-12-05

An owner-supplied Neon project Usage screenshot, measured since December 1,
2026, reports compute 0.73 CU-hours, storage 53.03 MB, history 1.07 MB and
network transfer 762.47 MB. These are provider usage figures; the separately
observed 28,753,920-byte `neondb` PostgreSQL size is not the same measure.

The owner reported hosted page loading of approximately 2–4 seconds. This is
an informal observation without separate cold/warm measurements. Neon
monitoring screenshots show inactive/idle periods and a `neondb` size around
29 MB; they do not show cumulative CU-hours or establish a timed sleep/wake
test. Some connection metrics were marked unavailable in the screenshots.

Read-only privilege inspection against Neon confirmed SELECT on all eight
tables/views listed in `runtime_role.sql`, SELECT on all nine required audit
columns, and no INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES or TRIGGER table
privileges on those objects. The runtime role had none of the inspected
administrative attributes or role memberships. This is not a complete audit of
all database objects or historic credentials.

The current working-tree publication precheck found all present pinned files
matching their recorded hashes. Three of 197 tracked paths were not in the
publication allowlist: `.devcontainer/devcontainer.json`,
`dashboard/services/hosted_verification.py`, and
`tests/dashboard/test_hosted_verification.py`. This path/hash precheck is not a
content, history, license, or secret audit and does not authorize making the
private repository or model release public.

An owner-supplied Neon Billing screenshot shows Free Plan as the current plan
at $0/month, with displayed per-project allowances of 1 GB storage, autoscaling
to 2 CU, 100 compute hours and 10 branches. These are plan allowances, not
measured consumption; account usage was not visible in the screenshot.

An owner-supplied screenshot of the on-demand deployment check shows hosted
Python 3.11.18, the expected runtime role, TLS, SELECT and denied UPDATE on
`core.uci_clients`, and probabilities 0.0408461243 and 0.6340423822. Both
probabilities passed the 1e-6 reference comparison. One hosted database check
was 3,101 ms; it includes one connection and is not a page-load benchmark.
The screenshot does not independently identify the deployed commit or prove
permissions on all database objects. CI run 47474419350 for `ba94276` passed.
Numeric Neon plan usage, hosted page-load and sleep/wake performance, and the
remaining full acceptance and publication checks are still unverified.

After switching Streamlit secrets to the runtime URL, the owner reported a TLS
certificate error. Commit `25b05ab4566572e33cec2f35e7285fef2ca91155` uses the
bundled CA for this configuration and its CI passed. The owner subsequently
reported that Connected data loaded successfully. The exact hosted role and
TLS state were not independently inspected. A new on-demand deployment check
was tested locally against the Neon runtime role and private release: it
confirmed client TLS, SELECT and denied UPDATE on `core.uci_clients`, and
both reference probabilities. The check has not yet been run on Streamlit.
The owner confirmed that Neon is on the Free plan; numeric usage remains
unverified. The measured 5,700 ms local database check includes a connection
and is not a hosted page-load or performance benchmark.

The owner selected `https://credyrix-main.streamlit.app` as the staging URL
and confirmed the mobile and theme check after the mobile layout update.
Owner-supplied desktop and mobile recordings show navigation, connected data,
and model results; these recordings are not independent verification of every
interaction or the exact deployed commit. CI run 47468092829 for commit
`1cebbd1c8c75d803350c6e7261775b73ec8ae560` passed. Remote main was observed at
that commit; the hosted commit and Python runtime remain unconfirmed.

The six downloaded PostgreSQL XLSX reports were readable and each matched its
supplied manifest SHA-256 and byte count. All six CSV ZIP archives passed ZIP
integrity checks and their CSV files parsed; all six JSON reports parsed with
the expected report identifiers. Their separate ZIP and JSON manifests were
not supplied, so their checksums were not verified. The executive workbook
contains 30,000 labeled clients and 6,636 defaults (22.12%). Its formula check
has no cached result; native Excel recalculation was not verified.

The pinned private release was downloaded locally and both approved example
scenarios at an NTD 120,000 limit scored 0.0408461243 and 0.6340423822,
respectively, within 1e-6 of the references. This is local inference using the
private release, not an exact-precision measurement of hosted inference.
A direct Neon connection independently confirmed `credyrix_runtime`,
`neondb`, PostgreSQL 18.7, client TLS, SELECT permitted and UPDATE denied on
`core.uci_clients`; database size was 28,753,920 bytes. This does not establish
which role is configured in Streamlit secrets. Account plan usage and hosted
performance remain unverified. Browser access automation was unavailable.

The owner reported that connected data and the credit risk demo worked after
correcting the database URL and granting the GitHub token access to the private
repository. Exact hosted model probabilities, deployed runtime and the full
browser matrix have not been independently verified. Repository main was
confirmed at `9a671f59aae29f35cb7f83aacbcba14546267b1c`; the actual hosted
commit was not independently confirmed. CI run 47458271487 failed its Ruff
format check; the one-line formatting fix passed locally and remains unpushed.

Local Ruff lint and format checks passed, as did 65 non-integration tests.
Three read-only dashboard and reporting integration tests passed against the
Neon runtime role. Notebook 17 was executed in memory from a fresh kernel with
the Neon runtime connection: client TLS, read-only transaction and UPDATE
privilege checks passed; all seven metric groups and the executive report
matched the snapshot. The observed local provider cold/warm times were
5,042/2 ms; the warm observation includes caching and is not a hosted latency
measurement. Local PostgreSQL comparison was not configured. The unauthenticated
hosted health probe returned HTTP 303 and did not verify health.

Automated browser access was unavailable. All nine hosted pages, six report
types and actual downloads, hosted reference probabilities, desktop/mobile
layouts, light/dark themes, deployed runtime and secret role, hosted timings,
plan usage and security/publication review still need evidence. The owner
confirmed the Neon account is on the Free plan; actual usage was not checked.
Do not finalize v0.9.0 until the mandatory checks pass.

## Baseline and remote CI

Phase 8 uses `dev/phase-08-cloud-deployment` from
`385ee6d346a6ed6d8fbd92c908a00c5f1d4c2956`. GitHub confirmed that SHA
on the Phase 7 branch and `03ac919` on main. The separate worktrees and
unrelated main changes were preserved.

[GitHub Actions run 46880162629](https://github.com/Phonochron/Credyrix/actions/runs/46880162629)
ran on Ubuntu 26.04 with CPython 3.11.18. The job logs show locked
dependency installation, Ruff lint and formatting, PostgreSQL 17 service
startup, disposable database initialization, public ETL with zero
rejections, and **56 tests passed with no skips**, including the six
PostgreSQL integration tests. The committed ETL loaded 30,000 clients,
30,000 labels, 180,000 monthly records, 120 loans, 544 schedules and
425 raw synthetic payments. This run verifies the Phase 7 Linux test
environment, not a hosted Streamlit process or the new Phase 8 commit.
[Phase 8 CI run 47234977847](https://github.com/Phonochron/Credyrix/actions/runs/47234977847)
verified commit `7b7dba76108d97b0bcbe3944ce33dc29fe6ad47b` on Ubuntu 26.04.1
with Python 3.11.18. All 60 tests passed without skips and the Streamlit
Linux startup health check passed.

## Database and cost

The existing local PostgreSQL 17.4 database measured 42,036,371 bytes.
Neon Free's published 1 GB project storage cap accommodates that initial
size with headroom, subject to actual hosted usage, compute and transfer.
See [Neon plans](https://neon.com/docs/introduction/plans).
The proposed project is `credyrix` with PostgreSQL 17, database
`credyrix`, and Singapore if eligible. No paid services were activated
and no spend was incurred by this work. Actual cloud plan usage remains
unverified.

The role scripts were applied to a separate local copy of the approved
database. Runtime reads passed and an attempted write was denied. The
role has no creation privileges or administrative memberships. All seven
aggregate groups and the executive report also succeeded under that exact
runtime role and matched the approved snapshot. Neon
migration, hosted TLS and permissions, the cloud manifest and size, and
Neon-to-local reconciliation remain pending authenticated Neon access.

## Model and staging

The original E05 Feature Set A model and its metadata were checked against
the pinned SHA-256 values and sizes in the
[deployment guide](../../docs/DEPLOYMENT_GUIDE.md). Existing metadata checks
cover the feature schema, preprocessing, calibration and frozen threshold.
The prepared private GitHub release asset path uses numeric asset IDs,
HTTPS timeouts and bounded, hash-verified downloads. The token is omitted
from CDN requests. The two files are staged together before the existing
loader verifies their metadata. Successful loads are cached. The authorized [private model release](https://github.com/Phonochron/Credyrix/releases/tag/model-phase04-e05-v1)
contains the original model and metadata with matching published hashes.
The local app loader downloaded both private assets and matched inference
against the original files within 1e-6 for both approved examples
(0.0408461243 and 0.6340423822), with six explanation entries each.
Streamlit-hosted delivery and inference remain pending.

The E05 bundle has 19 features, uncalibrated probabilities and a frozen
threshold of 0.23. A local delivery fixture supplied the original verified
bytes. The resulting invented scenario probability, 0.040846, matched
local inference within 1e-6 and returned six explanation entries. A second
load reused the cache.

The Streamlit deployment coordinates, runtime secrets and recovery steps
are documented. Hosted startup, all nine pages, both hosted providers,
actual report downloads, desktop and mobile themes, hosted latency and
sleep/wake observations remain pending. No browser attempt was made without
an actual hosted target.

## Local verification and remaining work

Phase 8 passed 60 local tests with no skips, including six PostgreSQL
integration tests and four model retrieval cases. Dependency configuration
remains on Python 3.11 and uses the existing lockfile. Locked sync, Ruff
lint and formatting, and the 194-path publication audit passed.
Notebook 17 was executed from a clean kernel for its local checks. Without
cloud secrets and a staging origin, its Neon and hosted checks remain
pending. Native Excel recalculation remains unverified. Looker Studio
remains optional.

A01 and A03 are authorized. Neon migration and runtime verification were
completed as recorded below. Browser automation could not open Neon Console,
and account plan verification and private Streamlit staging remain pending. Configure only the read-only runtime URL and a repository-scoped
read token in Streamlit secrets. Model and metadata asset IDs are 829718469
and 829718450, respectively. No hosted URL, Neon usage, or browser evidence
is available. Verify all cloud acceptance criteria before v0.9.0 or Phase 9.

## Neon A01 verification update

The owner-provided dedicated Neon project uses branch production, database
`neondb`, direct endpoint and `neondb_owner`. PostgreSQL reports 18.7,
rather than the requested 17. Client libpq reported TLS in use with
`verify-full` and the local certifi CA bundle. The server-side
`pg_stat_ssl` row reported false, so this evidence verifies the client-to-Neon
connection and does not establish the provider's internal connection path.

Alembic reached 0004_business_analytics. The approved ETL committed with
zero rejections and manifest
26555f7d9836b04e4d413c5805ae03d39f2f7e9b17c3aed767b71f9138925654.
Direct counts are 30,000 clients, 30,000 outcomes, 180,000 monthly rows,
120 loans, 544 schedules and 425 payments. Defaults are 6,636 (22.12%).
Database size observed after loading was 28,680,192 bytes. The three focused
dashboard and reporting integration tests passed using the migration role,
including comparison of all seven groups to the verified snapshot.

The `credyrix_runtime` role was created and its generated connection URL
saved in the Windows User environment. A direct runtime connection used TLS
and the runtime verification SQL passed, including denied UPDATE and role
privilege checks. Provider plan and actual account usage remain unverified.
No hosted Streamlit verification was performed.

The three focused dashboard and reporting integration tests also passed
using the actual read-only runtime role, including all seven snapshot groups.

## Hosted verification update ? 2026-12-04

The owner supplied https://credyrix.streamlit.app as the deployed application.
The automated browser host was unavailable. An unauthenticated health probe
returned HTTP 303 in 616 ms, which does not establish application health.
The deployed branch, commit, runtime, private access configuration and
application logs were not independently visible to this session.

Notebook 17 executed in a fresh kernel with the Neon runtime URL and hosted
origin. The client connection reported TLS active, the runtime privilege
checks passed, and all seven Neon aggregate groups matched the verified
snapshot. A local client measured 17,507 ms cold and 569 ms warm for provider
loading. These observations include network and application processing and
are not hosted Streamlit performance measurements. The local PostgreSQL
comparison was not configured in this execution. The hosted probe remained
unverified. The earlier 60-test GitHub Actions run remains the baseline.

Hosted model retrieval and both reference scenarios, all nine pages,
provider selection, six report types, actual downloads, desktop and mobile
layout, both themes, deployed secret scope, hosted logs, hosted performance,
and account Free plan and usage remain unverified. Phase 8 is INCOMPLETE.

## PostgreSQL aggregate optimization

Dashboard monthly distributions and transitions now aggregate in PostgreSQL.
The application receives monthly and status summaries instead of 180,000
monthly records. Client-level observations remain for existing statistical
contrasts. On a local-to-Neon observation, cold and warm loads took 4.31
and 0.45 seconds. Notebook 17 observed 4.384 and 0.431 seconds. Earlier
observations included 83.27 seconds cold and 0.45 seconds warm; conditions
were not controlled, so these timings are indicative rather than a speedup
guarantee. Seven aggregate groups and reporting were reconciled against
the approved snapshot with 1e-12 numerical tolerance for floating point
averages. Three Neon integration tests and 55 dashboard/unit tests passed.
Notebook 17 executed; hosted health returned HTTP 303 and remains unverified.
The working-tree publication audit failed because the local
uci_monthly_history.csv checksum does not match its pinned value. Review
the data separately before publication. No deployment update was made.
