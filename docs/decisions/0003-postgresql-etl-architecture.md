# ADR 0003 - PostgreSQL ETL architecture

Status: accepted for the local Phase 2 foundation.

Use Alembic for the schema revisions, SQLAlchemy for environment-based connection
and transaction management, and psycopg COPY for predictable batch ingestion.
Validate the immutable public snapshot against its pinned manifest and adapters
before loading. Replacing the snapshot within a transaction keeps repeat runs
idempotent and avoids stale records from incremental upserts. Store outcomes
apart from reusable UCI features.

Query analytics through views and maintain separate synthetic tables. Configure separate read-only roles before sharing the database.
Use primary and foreign keys plus post-load reconciliation for invariants that
span multiple rows. Full replacement suits this small static dataset. Any future
incremental or hosted ingestion requires a new decision.
