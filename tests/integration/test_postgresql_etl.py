"""Real PostgreSQL integration tests on a dedicated disposable database."""

import os
from pathlib import Path

import pandas as pd
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError

from credyrix.database import etl
from credyrix.database.connection import database, database_url
from credyrix.ingestion.uci import SOURCE_COLUMNS, monthly_history, normalize
from credyrix.transformation.synthetic import generate

pytestmark = pytest.mark.integration


@pytest.fixture(scope="module")
def migrated():
    variable = "CREDYRIX_TEST_DATABASE_URL"
    if not os.getenv(variable):
        pytest.skip(f"Set {variable} to run real PostgreSQL integration")
    url = database_url(variable)
    if (
        url.host not in {"127.0.0.1", "localhost", "::1"}
        or url.database != "credyrix_phase02_test"
    ):
        pytest.fail(
            "Integration tests require the loopback disposable credyrix_phase02_test database"
        )
    config = Config(str(Path(__file__).resolve().parents[2] / "alembic.ini"))
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("CREDYRIX_DATABASE_URL", url.render_as_string(hide_password=False))
        with database() as engine:
            assert not inspect(engine).has_table("alembic_version"), (
                "Supply an empty disposable database"
            )
            command.upgrade(config, "head")
            try:
                yield engine
            finally:
                command.downgrade(config, "base")
                assert not {"staging", "core", "analytics", "audit"} & set(
                    inspect(engine).get_schema_names()
                )
                with engine.begin() as conn:
                    conn.exec_driver_sql("DROP TABLE alembic_version")


def test_migration_constraints(migrated):
    with migrated.connect() as conn:
        assert (
            conn.exec_driver_sql("SELECT version_num FROM alembic_version").scalar_one()
            == "0004_business_analytics"
        )
    for sql in (
        "INSERT INTO core.uci_outcomes VALUES (9876,1)",
        "INSERT INTO core.synthetic_payments VALUES (999,1,'2024-01-01',100,'original_synthetic')",
        "INSERT INTO core.uci_clients VALUES (1,-5,1,1,1,25)",
        "INSERT INTO core.uci_clients VALUES (1,5,1,1,1,25),(1,5,1,1,1,25)",
    ):
        with pytest.raises(IntegrityError), migrated.begin() as conn:
            conn.exec_driver_sql(sql)


def test_copy_reconciliation_and_atomic_repeat(migrated, monkeypatch):
    row = [[1] * len(SOURCE_COLUMNS)]
    clients = normalize(pd.DataFrame(row, columns=SOURCE_COLUMNS))
    frames = dict(
        zip(
            etl.TABLES,
            (clients, monthly_history(clients), *generate(7, 4)),
            strict=True,
        )
    )
    monkeypatch.setattr(etl, "snapshot", lambda _: ("fixture", frames, {}))
    first = etl.run(migrated)
    repeat = etl.run(migrated)
    assert (
        first["loaded_counts"]
        == repeat["loaded_counts"]
        == {
            **{name: len(frame) for name, frame in frames.items()},
            "uci_outcomes": 1,
        }
    )
    with migrated.connect() as conn:
        assert (
            conn.exec_driver_sql(
                "SELECT sum(client_rows) FROM analytics.uci_monthly_summary"
            ).scalar_one()
            == 6
        )
        assert conn.exec_driver_sql(
            "SELECT count(*) FROM analytics.synthetic_schedule_status"
        ).scalar_one() == len(frames["synthetic_schedules"])
        columns = conn.exec_driver_sql(
            "SELECT * FROM analytics.uci_client_features"
        ).keys()
        assert "default_payment_next_month" not in columns

    replace = etl._replace_core

    def fail_after_replacement(conn):
        replace(conn)
        conn.exec_driver_sql("UPDATE core.uci_clients SET credit_limit_ntd = -1")

    monkeypatch.setattr(etl, "_replace_core", fail_after_replacement)
    with pytest.raises(RuntimeError, match="rolled back"):
        etl.run(migrated)
    with migrated.connect() as conn:
        assert etl._counts(conn, "core", etl.CORE) == repeat["loaded_counts"]
        assert (
            conn.exec_driver_sql(
                "SELECT credit_limit_ntd FROM core.uci_clients"
            ).scalar_one()
            == 1
        )
        assert (
            conn.exec_driver_sql(
                "SELECT count(*) FROM audit.etl_runs WHERE status = 'rolled_back'"
            ).scalar_one()
            == 1
        )
        assert (
            conn.exec_driver_sql(
                "SELECT count(*) FROM audit.etl_runs WHERE status = 'committed'"
            ).scalar_one()
            == 2
        )


def test_business_views_preserve_grain_and_align_paid_proxy(migrated):
    from credyrix.analytics.portfolio import portfolio, read_uci

    with migrated.connect() as conn:
        conn.exec_driver_sql("""
            INSERT INTO core.uci_clients VALUES (2,100,1,1,1,25),(3,250,1,1,1,25)
        """)
        conn.exec_driver_sql("INSERT INTO core.uci_outcomes VALUES (2,1)")
        conn.exec_driver_sql("""
            INSERT INTO core.uci_monthly_history VALUES
             (2,'2005-04-01',1,100,15),(2,'2005-05-01',0,0,50),
             (2,'2005-06-01',2,25,10),(2,'2005-08-01',1,80,20)
        """)
        clients, months = read_uci(conn)
        fixture = months.loc[months.client_id.eq(2)]
        assert len(fixture) == 4
        assert fixture.paid_to_prior_bill_proxy.dropna().tolist() == [0.5]
        assert fixture.prior_contiguous_status.count() == 2
        result = portfolio(clients.loc[clients.client_id.isin([2, 3])], fixture)
        assert result["clients"] == 2
        assert result["labeled_clients"] == 1
        assert result["observed_default_share"] == 1.0
        assert result["eligible_paid_bill_rows"] == 1
        sql = conn.exec_driver_sql("""
            SELECT count(*) FROM core.uci_clients c
            LEFT JOIN core.uci_outcomes o USING (client_id)
            WHERE c.client_id IN (2,3) AND o.default_payment_next_month = 1
        """).scalar_one()
        assert sql == result["observed_defaults"]
