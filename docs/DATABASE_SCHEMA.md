# PostgreSQL schema

Migration `0003_public_etl` defines the schema. The three analytics views are
defined in `sql/views/public_views.sql` and loaded by that revision. Use a new
migration for schema or view changes.

```mermaid
erDiagram
    UCI_CLIENT ||--|| UCI_OUTCOME : labels
    UCI_CLIENT ||--o{ UCI_MONTH : records
    SYNTHETIC_LOAN ||--|{ SYNTHETIC_SCHEDULE : schedules
    SYNTHETIC_SCHEDULE ||--o| SYNTHETIC_PAYMENT : records
```

| Schema | Objects | Purpose |
|---|---|---|
| staging | Five unlogged typed tables named for input files | Transactional COPY batches, keyed and reconciled when loaded into core |
| core | uci_clients, uci_outcomes, uci_monthly_history | One row per client, one labeled row per client, and one row per client and observed month |
| core | synthetic_loans, synthetic_schedules, synthetic_payments | Independent synthetic identifiers. Schedules and payments use the pair (loan_id, number) |
| analytics | uci_client_features, uci_monthly_summary, synthetic_schedule_status | Label-free client features, six historical monthly aggregates, and a schedule-grain left join |
| audit | etl_runs | Per-run status, counts, times, error class and hashes |

The month is stored as its first day to represent the month grain, not as a
transaction date. UCI money is integral NTD, with signed statement amounts
and nonnegative recorded payments. Synthetic money is integral demo cents.
PostgreSQL bigint stores both without floating-point rounding. All core fields
are non-null. Positive keys, valid code scopes, amounts, original synthetic
origin, and relationship constraints are checked where the source supports them.
FKs are local to their respective family. PK indexes already support client- and
loan-leading lookups. No additional index was justified by this workload.

An inner join on the payment pair selects recorded payments. A left join from
schedule to payment keeps every obligation without duplicating it. Aggregate
monthly history per client before joining it to client-grain metrics.
