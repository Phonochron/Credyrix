"""Phase 2 schemas for the approved public datasets."""

from alembic import op

revision = "0003_public_etl"
down_revision = None

DDL = """
CREATE SCHEMA staging;
CREATE SCHEMA core;
CREATE SCHEMA analytics;
CREATE SCHEMA audit;

CREATE TABLE core.uci_clients (
    client_id integer PRIMARY KEY CHECK (client_id > 0),
    credit_limit_ntd bigint NOT NULL CHECK (credit_limit_ntd > 0),
    sex_code smallint NOT NULL,
    education_code smallint NOT NULL,
    marriage_code smallint NOT NULL,
    age_years smallint NOT NULL CHECK (age_years > 0)
);
CREATE TABLE core.uci_outcomes (
    client_id integer PRIMARY KEY REFERENCES core.uci_clients,
    default_payment_next_month smallint NOT NULL CHECK (default_payment_next_month IN (0,1))
);
CREATE TABLE core.uci_monthly_history (
    client_id integer NOT NULL REFERENCES core.uci_clients,
    month date NOT NULL CHECK (
        month BETWEEN DATE '2005-04-01' AND DATE '2005-09-01' AND EXTRACT(DAY FROM month) = 1
    ),
    repayment_status_code smallint NOT NULL CHECK (repayment_status_code BETWEEN -2 AND 9),
    bill_ntd bigint NOT NULL,
    paid_ntd bigint NOT NULL CHECK (paid_ntd >= 0),
    PRIMARY KEY (client_id, month)
);
CREATE TABLE core.synthetic_loans (
    loan_id integer PRIMARY KEY CHECK (loan_id > 0),
    originated date NOT NULL,
    principal_cents bigint NOT NULL CHECK (principal_cents > 0),
    installments smallint NOT NULL CHECK (installments > 0),
    dataset_origin text NOT NULL CHECK (dataset_origin = 'original_synthetic')
);
CREATE TABLE core.synthetic_schedules (
    loan_id integer NOT NULL REFERENCES core.synthetic_loans,
    number smallint NOT NULL CHECK (number > 0),
    due date NOT NULL,
    due_cents bigint NOT NULL CHECK (due_cents > 0),
    dataset_origin text NOT NULL CHECK (dataset_origin = 'original_synthetic'),
    PRIMARY KEY (loan_id, number)
);
CREATE TABLE core.synthetic_payments (
    loan_id integer NOT NULL,
    number smallint NOT NULL,
    paid_on date NOT NULL,
    paid_cents bigint NOT NULL CHECK (paid_cents > 0),
    dataset_origin text NOT NULL CHECK (dataset_origin = 'original_synthetic'),
    PRIMARY KEY (loan_id, number),
    FOREIGN KEY (loan_id, number) REFERENCES core.synthetic_schedules
);

CREATE UNLOGGED TABLE staging.uci_clients AS TABLE core.uci_clients WITH NO DATA;
ALTER TABLE staging.uci_clients ADD COLUMN default_payment_next_month smallint;
CREATE UNLOGGED TABLE staging.uci_monthly_history AS TABLE core.uci_monthly_history WITH NO DATA;
CREATE UNLOGGED TABLE staging.synthetic_loans AS TABLE core.synthetic_loans WITH NO DATA;
CREATE UNLOGGED TABLE staging.synthetic_schedules AS TABLE core.synthetic_schedules WITH NO DATA;
CREATE UNLOGGED TABLE staging.synthetic_payments AS TABLE core.synthetic_payments WITH NO DATA;

CREATE TABLE audit.etl_runs (
    run_id uuid PRIMARY KEY,
    profile text NOT NULL CHECK (profile = 'uci_public_demo'),
    manifest_sha256 text,
    started_at timestamptz NOT NULL,
    ended_at timestamptz NOT NULL CHECK (ended_at >= started_at),
    status text NOT NULL CHECK (status IN ('committed', 'rolled_back')),
    source_counts jsonb NOT NULL,
    loaded_counts jsonb NOT NULL,
    rejected_rows integer NOT NULL CHECK (rejected_rows >= 0),
    error_code text,
    duration_ms bigint NOT NULL CHECK (duration_ms >= 0),
    checksums jsonb NOT NULL
);
"""


def upgrade():
    from credyrix.config import PROJECT_ROOT

    views = (PROJECT_ROOT / "sql/views/public_views.sql").read_text(encoding="utf-8")
    for statement in (DDL + views).split(";"):
        if statement.strip():
            op.execute(statement)


def downgrade():
    if (
        op.get_bind().exec_driver_sql("SELECT current_database()").scalar_one()
        != "credyrix_phase02_test"
    ):
        raise RuntimeError(
            "Downgrade is only supported in the disposable Phase 2 test database"
        )
    for view in (
        "synthetic_schedule_status",
        "uci_monthly_summary",
        "uci_client_features",
    ):
        op.execute(f"DROP VIEW analytics.{view}")
    op.execute("DROP TABLE audit.etl_runs")
    for schema in ("staging", "core"):
        for name in (
            "synthetic_payments",
            "synthetic_schedules",
            "synthetic_loans",
            "uci_monthly_history",
            "uci_outcomes",
            "uci_clients",
        ):
            if schema == "core" or name != "uci_outcomes":
                op.execute(f"DROP TABLE {schema}.{name}")
    for schema in ("analytics", "audit", "staging", "core"):
        op.execute(f"DROP SCHEMA {schema}")
