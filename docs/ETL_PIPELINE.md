# Local PostgreSQL and ETL

Create an empty local PostgreSQL database dedicated to Credyrix. Use PostgreSQL
17 and a local authenticated role that can create schemas. A local Compose
instance works when Docker Engine is available. An existing PostgreSQL
installation can also provide binaries for a separate cluster. The verified
Windows environment used `initdb`, `pg_ctl`, and `createdb` from PostgreSQL 17.4,
with a SCRAM password and a listener on 127.0.0.1:55432. Use a different
port or database name if occupied. Keep cluster files and passwords outside
the committed tree. Supply environment variables in the shell using
[.env.example](../.env.example) as a template. Percent-encode special password
characters in connection URLs.

```powershell
uv sync --locked
uv run alembic upgrade head
uv run alembic current
uv run python scripts/run_etl.py --profile uci_public_demo
uv run python scripts/run_etl.py --profile uci_public_demo
uv run python scripts/execute_database_notebooks.py
```

Install the kernel using the instructions in [notebooks/README.md](../notebooks/README.md).
The CLI validates the pinned manifest, UCI source and all five output files.
It verifies each table against the approved UCI or original synthetic adapter,
then COPYs CSV in bounded chunks into staging. It rejects an invalid snapshot
as a unit. No row-level quarantine is performed and rejected_rows counts
individual quarantined records, so it remains zero when a snapshot is refused.

An advisory lock serializes cooperating ETL runs. In one transaction, the
pipeline replaces staging and core snapshots, validates row counts and
relationships, and records success. PostgreSQL constraint failure rolls back
data changes, and a separate audit transaction records the failure class when
the database is available. A committed audit row is visible only after the
load commits. The elapsed metric covers validation and loading up to the
audit write and excludes final commit latency. Audit rows contain source and
core counts, manifest and table hashes, UTC timestamps, and no connection strings
or record payloads. Repeating the same input reproduces core rows and adds
one audit record.

Use `uv run pytest -q -m "not integration"` for unit tests. For integration,
set `CREDYRIX_TEST_DATABASE_URL` to an empty local database named
`credyrix_phase02_test`, then run `uv run pytest -q -m integration`. The suite
verifies migrations in both directions and rolls back a forced ETL failure.
The migration refuses downgrade on other database names. Back up the
development database before future migration changes. The database is disposable
and the pipeline assumes exclusive ownership of its own four schemas.

Analytics includes 16 versioned examples and 3 views. Use the
[UCI attribution notice](DATA_LICENSES.md) when distributing derived results.
