# Phase 8 completion

**INCOMPLETE.** Local staging preparation is implemented. Neon, the private
model assets, and the Streamlit application have not been provisioned or
deployed. No hosted URL or deployed commit is available. The package
remains v0.8.0.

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
A Linux startup check is staged for the next authorized CI run. Its YAML
and Bash syntax passed local validation.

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
Neon-to-local reconciliation remain pending external authorization.

## Model and staging

The original E05 Feature Set A model and its metadata were checked against
the pinned SHA-256 values and sizes in the
[deployment guide](../../docs/DEPLOYMENT_GUIDE.md). Existing metadata checks
cover the feature schema, preprocessing, calibration and frozen threshold.
The prepared private GitHub release asset path uses numeric asset IDs,
HTTPS timeouts and bounded, hash-verified downloads. The token is omitted
from CDN requests. The two files are staged together before the existing
loader verifies their metadata. Successful loads are cached. Hosted
artifact delivery and inference have not been exercised, and the original
model was not uploaded or modified.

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

The next authorized steps are an audited branch push, creation of the
dedicated Free Neon project and private Streamlit staging, and separate
approval for the exact private model assets. Enter real credentials only in
the secure local environment or provider secrets interface. Verify all cloud
acceptance criteria before v0.9.0, a release commit, or Phase 9.
