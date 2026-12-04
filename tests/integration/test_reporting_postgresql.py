"""Verify actual PostgreSQL report scopes against the approved dashboard data."""

import os

import pytest
from test_dashboard_providers import assert_equivalent

from dashboard.services.reporting_service import report_data

pytestmark = pytest.mark.integration


def test_postgresql_reporting_scopes():
    if not os.getenv("CREDYRIX_DATABASE_URL"):
        pytest.skip("Set CREDYRIX_DATABASE_URL for real report verification")
    live, metadata = report_data("postgresql", "executive")
    snapshot, _ = report_data("snapshot", "executive")
    for key in (
        "portfolio_summary",
        "customer_segments",
        "monthly_payment_metrics",
        "synthetic_lending_metrics",
        "model_evaluation",
    ):
        assert_equivalent(live[key], snapshot[key])
    assert metadata["source_mode"] == "postgresql"
    assert len(live["statistical_analysis"]) == 4
    scoped, _ = report_data("postgresql", "portfolio", limits=(10000, 100000))
    assert 0 < scoped["portfolio_summary"][0]["clients"] < 30000
    empty, _ = report_data("postgresql", "portfolio", limits=(1, 1))
    assert empty["portfolio_summary"][0]["observed_default_share"] is None
    loans, _ = report_data(
        "postgresql", "synthetic", loan_scope="Loans without overdue schedules"
    )
    assert loans["synthetic_lending_metrics"][0]["overdue_schedules"] == 0
