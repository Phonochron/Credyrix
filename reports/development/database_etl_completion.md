# Database and ETL completion

**Status: PASS for the public profile at v0.3.0.**

Implemented local PostgreSQL database and ETL on `dev/phase-02-database-etl`,
an isolated worktree based on approved release
`a0b9b28e7b7bbe37a8a5ed8a20a5170d1a1282d0`. Baseline uv lock, locked sync,
Ruff lint and format, and all 11 baseline tests passed. The research worktree
was preserved. Docker Compose was installed but its engine was unavailable.
Testing used PostgreSQL **17.4** on Windows, with a fresh loopback cluster and
separate development and disposable test databases.

## Schema and actual row reconciliation

The [schema and ERD](../../docs/DATABASE_SCHEMA.md) describe staging, core,
analytics and audit. Alembic upgraded the empty development database to
`0003_public_etl` and `alembic current` reported that revision as head.
Real integration tests upgraded and downgraded a disposable database and
verified removal of the four schemas on downgrade.

| Input | Source and staging | Core |
|---|---:|---:|
| uci_clients | 30,000 | 30,000 clients and 30,000 one-to-one outcomes |
| uci_monthly_history | 180,000 | 180,000 |
| synthetic_loans | 120 | 120 |
| synthetic_schedules | 544 | 544 |
| synthetic_payments | 425 | 425 |

The loader validated manifest SHA-256
`26555f7d9836b04e4d413c5805ae03d39f2f7e9b17c3aed767b71f9138925654`.
Runs `1713d2ee-8c67-4183-970d-1647c1388bd3` and
`c7421232-62ca-4b88-818f-0c8d8b126837` both committed with zero rejected rows,
identical counts and input hashes, and zero duplicate core keys. Their
validation and load times before the audit write were 2,922 ms and 3,709 ms.
A real integration test injected an invalid update after replacing core rows.
The previous committed values remained and the failed run had a separate
rolled-back audit entry. A successful transaction and successful row
validation are tracked separately from failure logging.

## SQL and notebooks

All **16** [SQL examples](../../sql/analytics/phase_02_examples.sql) executed
on PostgreSQL. They cover grain and coverage (01-03), UCI descriptive and
window queries (04-08), synthetic joins, amounts and reconciliation (09-14),
and run consistency and label exclusion (15-16). The views have no cross-source
joins. The synthetic left join retained all 544 schedules while the corresponding
inner join matched 425. UCI had six history rows per client and zero orphans.

The client-month query used its existing PK in an Index Only Scan and ran
in 0.152 ms. The all-month view used an Aggregate over Gather Merge and
ran in 47.656 ms. Both were measured with EXPLAIN ANALYZE and BUFFERS after
ANALYZE. Reported shared reads were zero, with 4 and 2,656 shared hits.
These are single warm-cache measurements on a local instance, not a
production throughput estimate. No extra index was added.

All three Phase 2 notebooks executed in clean kernels. They verified metadata
and join behavior, executed the SQL and plans, and checked row counts,
duplicate keys, validated foreign keys, repeated-run audit rows, and
transaction rollback. They retain aggregate outputs. Jupyter emitted the
usual local Windows event-loop and TCP warnings.

## Final checks and readiness

Dependency lock, locked synchronization, Ruff lint and format, **13 unit
tests** and **2 PostgreSQL integration tests** passed. The final candidate
was checked against the exact publication allowlist. The approved UCI raw
CSV, public manifest, and five transformed outputs remained byte-identical
to the public baseline. Research data was not accessed or reprocessed.
The UCI license and attribution notice remain in the public tree. The
development branch is local and separate from main.

The schema targets a static educational snapshot. Full replacement suits
this dataset size, and no live incremental ingestion or hosted database was
tested. UCI outcomes are separated from the feature view. Database access
roles, production operations, and further interpretation require later work.
The public database foundation is ready for Phase 3 review.
