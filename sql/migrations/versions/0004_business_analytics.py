"""Add public, label-free monthly and client history views."""

from alembic import op

from credyrix.config import PROJECT_ROOT

revision = "0004_business_analytics"
down_revision = "0003_public_etl"


def upgrade():
    sql = (PROJECT_ROOT / "sql/views/business_analytics.sql").read_text(
        encoding="utf-8"
    )
    for statement in sql.split(";"):
        if statement.strip():
            op.execute(statement)


def downgrade():
    op.execute("DROP VIEW analytics.uci_client_history")
    op.execute("DROP VIEW analytics.uci_month_observations")
