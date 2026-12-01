# Analytics methodology

The Phase 3 worktree uses its own local PostgreSQL development database loaded
from the same verified public snapshot. Alembic revision
`0004_business_analytics` adds label-free monthly and customer summaries.
The aggregate runner opens one repeatable-read, read-only transaction and
compares representative SQL and Python results before writing files.

UCI has one row per client, one label per labeled client and six recorded
months per complete client. PostgreSQL first aggregates history at client
grain. A one-to-one left join attaches labels only for exploratory analytics.
Payment timing follows the [official UCI data description](https://archive.ics.uci.edu/dataset/350/defaultofcreditcardclients).
The ratio uses paid in month t and the positive bill in the previous calendar
month as a proxy; no payment-to-statement allocation can be recovered. April
has no observed prior month. Missing and underspecified codes are tracked
separately. Positive codes measure recorded delay categories rather than a
directly observed cash delinquency ledger.

Synthetic obligations and payments use a fixed 2024-09-30 cutoff. Payments
allocate by their existing composite key, including early payments. Multiple
payments aggregate at that key. The tested release snapshot contains at most
one per key, while fixtures exercise multiple, partial, late, future and
excess payments. The collected numerator caps matured allocations at their
scheduled amount. Cash for future obligations and excess stay separate.
Days past due apply to underfunded schedules strictly before the cutoff.
No PAR30 or outstanding principal measure is supported.

## Reproduce

Use a dedicated local database and set the connection environment variables
as described in the [ETL guide](ETL_PIPELINE.md). Run:

```powershell
uv sync --locked
uv run alembic upgrade head
uv run python scripts/run_etl.py --profile uci_public_demo
uv run python scripts/run_business_analytics.py
uv run python scripts/execute_business_notebooks.py
```

The runner writes aggregate JSON and CSV under `artifacts/metrics/` and the
executive report under `reports/business/`. Notebooks save PNGs under
`artifacts/figures/` and retain charts and aggregate outputs in the notebooks.
Timing and kernel metadata are outside the reproducibility check.
See the [metric catalog](BUSINESS_METRICS.md) and [statistical plan](STATISTICAL_ANALYSIS.md).

## Leakage boundaries

History and labels are separate in storage and in reusable history views.
The outcome joins in Phase 3 are for exploratory comparison. These findings
do not supply an independent predictive evaluation. Future predictive work
must establish train-only transformations and threshold selection, protect
held-out labels, and independently verify feature timing. No demographic
eligibility rules or models were built.
