# Architecture

Future flow: source data ? ingestion and validation ? transformations and relational storage ? analytics and features ? local model training and evaluation ? reports and visualization. The `src/credyrix` package will house modular implementations as phases require them; notebooks orchestrate reproducible analysis. Configuration, SQL, tests, data, reports, and artifacts have separate directories.

Phase 0 contains no pipeline, database, trained model, dashboard, or cloud resources. Raw and processed data and generated artifacts remain local; code, documentation, locks, and approved small fixtures may be tracked.

## Dataset profiles

The UCI adapter directly verifies a pinned official CSV, validates the source schema, and materializes client and monthly history tables. A separate seeded generator produces synthetic loan, schedule and payment tables using original rules. The public publication allowlist excludes local research inputs and derivatives. See [ADR 0002](decisions/0002-dual-dataset-architecture.md).

## Database and ETL: PostgreSQL

A local PostgreSQL instance supports typed staging, separate normalized UCI and
synthetic core tables, descriptive analytics views, and audit logs. The UCI
outcome has its own table and is absent from the features view. See the
[database schema](DATABASE_SCHEMA.md), [ETL instructions](ETL_PIPELINE.md), and
[architecture decision](decisions/0003-postgresql-etl-architecture.md).

## Business analytics analytics

PostgreSQL monthly and client-history views preserve source grain and exclude
labels. Python analytics reconciles SQL outputs, calculates uncertainty and
writes aggregate artifacts. Synthetic allocation uses its own tables and
units. See [analytics methodology](ANALYTICS_METHODOLOGY.md).

## Credit risk modeling experiments

The modeling modules extract the pinned UCI snapshot and verify it against
the official local data. Separate feature, training and evaluation modules
record split fingerprints, fit development-only candidates, freeze an
artifact and perform one internal-test evaluation. No customer decisions or
service integration are part of Credit risk modeling. See the
[experiment protocol](EXPERIMENT_PROTOCOL.md).

## Dashboard dashboard

The Streamlit application consumes aggregate services over a read-only
PostgreSQL transaction or the explicitly selected checksum-verified local
snapshot. Frozen model evidence and optional trusted local inference are
independent of analytical filters. See [dashboard guide](DASHBOARD_GUIDE.md).

## Reporting and business intelligence reporting

The reporting service reuses explicit dashboard providers and analytics.
The reporting package owns table definitions, validation, serialization,
Excel construction, and checksums. The CLI and Streamlit page share that service.

System integration validates the full public ETL-to-report flow in a separate local
database. Streamlit can import the checkout directly in a dependencies-only
environment. See [deployment readiness](DEPLOYMENT_READINESS.md).

Cloud deployment prepares private Streamlit staging with separate Neon migration
and runtime access. The hosted model loader verifies approved asset bytes
before loading. See [deployment guide](DEPLOYMENT_GUIDE.md).
