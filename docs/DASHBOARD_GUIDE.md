# Dashboard guide

Start from the project root so the dashboard package and local Streamlit
configuration resolve:

```powershell
uv sync --locked
uv run python -m streamlit run dashboard/app.py
```

Open the local URL printed by Streamlit. Use the Settings theme options for
light, dark or system appearance. This workspace is educational and must
not be used to approve or reject credit.

| Page | Use |
|---|---|
| Executive overview | Historical UCI population, outcomes, limit and approved insights |
| UCI portfolio | Client-grain segments, Wilson intervals and credit limit distribution |
| Payment intelligence | Six historical months, amounts, codes, transitions and proxies |
| Synthetic lending | Independent loan cash allocation and days past due at a fixed cutoff |
| Credit risk demo | Score invented scenarios using the verified local artifact |
| Model performance | Development comparison, frozen internal test, SHAP and subgroup evidence |
| Data governance | Attribution, data checksums, ETL history and row reconciliation |
| Business insights | Approved Phase 3 findings, methods, implications and limits |

## Data modes

Verified snapshot is the default. Its version/date and manifest fingerprint
are pinned in the publication allowlist. The date describes its capture,
not the UCI observation period. Month selection and segment dimension remain
available. Recomputing credit ranges, repayment-history cohorts and synthetic
loan status requires PostgreSQL. Both modes show source and scope explicitly.

Set CREDYRIX_DATABASE_URL in the shell to a local PostgreSQL instance loaded
with the approved public snapshot and Phase 3 views. See
[ETL setup](ETL_PIPELINE.md). Select PostgreSQL in the sidebar. Queries
use read-only repeatable-read transactions. The latest ETL fingerprint must
match the approved manifest. Use a separate SELECT-only role for shared
environments. Unavailable or invalid PostgreSQL evidence produces an error
and stays in PostgreSQL mode until the user explicitly switches.

Only aggregate bundles are cached, for at most 120 seconds. Keys incorporate
the approved manifest, the last committed ETL timestamp, database location,
evidence version and filter arguments where applicable. The connection is
disposed after each transaction. The app does not cache the connection URL.
A snapshot file is checked against its pinned bytes before rendering.

The portfolio's selected filters affect client counts, label counts and
segment rates. Its full-history distribution is explicitly labeled separately.
Payment filters select contiguous observed months. The transition matrix
includes only pairs with both endpoints selected. Eligibility for lagged ratios
still follows the real previous observation. The repeated-history count is
labeled as full-period context. Synthetic status is determined by whether a
loan has an overdue schedule at the fixed cutoff, and the page recomputes the
selected loans' due amounts and payments. Model performance is independent
of operational and historical filters.

## Model evidence and inference

Set CREDYRIX_DASHBOARD_MODEL_ROOT to a trusted local project directory
containing the Phase 4 artifact and freeze metadata under artifacts/.
The committed reference independently pins the model SHA-256, schema,
preprocessing, threshold and manifest. The asset is checked before opening
the joblib file. Without the artifact, only inference is disabled. Model
performance remains available from pinned aggregate evidence. Never point
the application at an untrusted model or accept serialized uploads.
Model scoring uses original controlled scenarios with no personal data.
A production distribution would require an immutable, signed artifact with
audited provenance, a separately pinned verification key, and compatible
locked dependencies; no deployment was configured.

To reproduce the snapshot from the approved local database and existing
frozen Phase 4 evidence, run:

```powershell
uv run python -m scripts.build_dashboard_snapshot --model-root PATH_TO_PHASE4_WORKTREE
```

Update the configured snapshot date/version before creating a materially new
capture. Review snapshot changes and attribution before approving a new hash.
The generator reads existing test results and does not fit or evaluate again.

## Verification

Run `uv run pytest -q tests/dashboard` for AppTest. Run integration
tests using the existing disposable test database and a loaded public
development database. For the validation notebook, configure PostgreSQL
and the frozen artifact, then run
`uv run python -m scripts.execute_dashboard_notebook`.
`reports/development/dashboard_completion.md` records measured results.
Future hosting may use Streamlit Community Cloud with Neon and separately
managed read-only secrets. This phase is local only.

## Reporting Center

Preview an approved aggregate scope, generate a workbook or data export, and
download its checksum manifest. See [reporting guide](REPORTING_GUIDE.md).
