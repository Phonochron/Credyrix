"""Real read-only provider reconciliation with the committed snapshot."""

import os

import pytest

from dashboard.services.analytics_service import lending_scope, portfolio_scope
from dashboard.services.data_provider import DataUnavailable, load, read_transaction

pytestmark = pytest.mark.integration


def assert_equivalent(actual, expected):
    if isinstance(expected, dict):
        assert actual.keys() == expected.keys()
        for key in expected:
            assert_equivalent(actual[key], expected[key])
    elif isinstance(expected, list):
        assert len(actual) == len(expected)
        for a, b in zip(actual, expected, strict=True):
            assert_equivalent(a, b)
    elif isinstance(expected, float):
        assert actual == pytest.approx(expected, rel=1e-12, abs=1e-12)
    else:
        assert actual == expected


def test_dashboard_providers_reconcile():
    if not os.getenv("CREDYRIX_DATABASE_URL"):
        pytest.skip("Set CREDYRIX_DATABASE_URL for real dashboard verification")
    live, offline = load("postgresql"), load("snapshot")
    for key in (
        "portfolio",
        "segments",
        "monthly",
        "statuses",
        "transitions",
        "synthetic",
        "insights",
    ):
        assert_equivalent(live[key], offline[key])
    assert live["latest"]["manifest_sha256"] == offline["latest"]["manifest_sha256"]
    assert live["portfolio"]["clients"] == 30_000


def test_dashboard_filters_and_read_only():
    if not os.getenv("CREDYRIX_DATABASE_URL"):
        pytest.skip("Set CREDYRIX_DATABASE_URL for real dashboard verification")
    with read_transaction() as conn:
        assert conn.exec_driver_sql("SHOW transaction_read_only").scalar_one() == "on"
        filtered = portfolio_scope(conn, 10_000, 100_000, "Two or more positive months")
        empty = portfolio_scope(conn, 1, 1, "All histories")
        assert 0 < filtered["labeled"] <= filtered["clients"] < 30_000
        assert empty == {
            "clients": 0,
            "labeled": 0,
            "default_share": None,
            "segments": [],
        }
        count_by_dimension = [
            sum(
                row["clients"]
                for row in filtered["segments"]
                if row["dimension"] == dim
            )
            for dim in ("credit_limit_ntd", "positive_months")
        ]
        assert count_by_dimension == [filtered["clients"], filtered["clients"]]
        overdue = lending_scope(conn, "Loans with overdue schedules")
        other = lending_scope(conn, "Loans without overdue schedules")
        assert overdue["loans"] + other["loans"] == 120
        assert other["overdue_schedules"] == 0
    with pytest.raises(DataUnavailable) as raised, read_transaction() as conn:
        conn.exec_driver_sql(
            "CREATE TABLE audit.dashboard_read_only_probe (value integer)"
        )
    assert raised.value.__suppress_context__
