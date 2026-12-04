"""Check aggregate and spreadsheet contracts."""

import csv
import json
from hashlib import sha256
from io import BytesIO, StringIO

import pytest
from openpyxl import load_workbook

from credyrix.reporting.excel import FORMULA, write_workbook
from credyrix.reporting.exports import safe_csv
from credyrix.reporting.templates import REPORTS
from credyrix.reporting.validation import validate_tables
from dashboard.services.reporting_service import (
    bi_files,
    report_data,
    report_files,
    reporting_settings,
)


def test_reporting_settings_reject_wrong_profile(tmp_path):
    config = tmp_path / "reporting.yaml"
    config.write_text("schema_version: 1\nprofile: home_credit_research\n")
    with pytest.raises(ValueError, match="configuration"):
        reporting_settings(config)


@pytest.mark.parametrize("report", REPORTS)
def test_report_workbooks(report):
    tables, metadata = report_data("snapshot", report)
    files = report_files(tables, metadata, "xlsx")
    name = f"credyrix-{report}.xlsx"
    assert (
        json.loads(files["manifest.json"])["artifacts"][name]["sha256"]
        == sha256(files[name]).hexdigest()
    )
    book = load_workbook(BytesIO(files[name]))
    assert len(book.sheetnames) == len(REPORTS[report]) + 2
    if report == "executive":
        summary = book["Executive Summary"]
        assert [summary[f"B{row}"].value for row in (6, 7, 8, 9)] == [
            6636,
            30000,
            0.2212,
            180000,
        ]
        assert summary["B11"].value == FORMULA
        assert summary["B8"].number_format == "0.00%"
        assert tables["synthetic_lending_metrics"][0]["recorded_payments"] == 414
        assert tables["synthetic_lending_metrics"][0]["total_payment_records"] == 425


def test_scope_and_denominator():
    with pytest.raises(ValueError, match="Connected data"):
        report_data("snapshot", "portfolio", limits=(10000, 100000))
    with pytest.raises(ValueError, match="payment report"):
        report_data("snapshot", "model", months=("2005-05-01", "2005-05-01"))
    tables, _ = report_data("snapshot", "payments", months=("2005-05-01", "2005-05-01"))
    assert sum(row["rows"] for row in tables["monthly_payment_metrics"]) == 30000
    assert tables["repayment_transitions"] == []
    empty = {
        "profile": "uci_public_demo",
        "observed_defaults": 0,
        "labeled_clients": 0,
        "observed_default_share": None,
    }
    validate_tables({"portfolio_summary": [empty]})
    with pytest.raises(ValueError, match="Invalid ratio"):
        validate_tables({"portfolio_summary": [{**empty, "observed_default_share": 0}]})
    with pytest.raises(ValueError, match="restricted"):
        validate_tables({"portfolio_summary": [{**empty, "client_id": 1}]})


def test_bi_determinism():
    first, second = bi_files("snapshot"), bi_files("snapshot")
    first.pop("manifest.json")
    second.pop("manifest.json")
    assert first == second
    rows = list(csv.DictReader(StringIO(first["customer_segments.csv"].decode())))
    selected = [row for row in rows if row["dimension"] == "positive_months"]
    assert sum(int(row["outcomes_1"]) for row in selected) == 6636
    assert sum(int(row["labeled_clients"]) for row in selected) == 30000
    assert safe_csv(" =1+1") == "' =1+1"
    assert safe_csv(-2) == -2


def test_workbook_text_cannot_become_a_formula():
    rows = {"model_evaluation": [{"metric": "example", "value": "=1+1"}]}
    first, second = (load_workbook(BytesIO(write_workbook(rows))) for _ in range(2))
    assert first.active["B6"].data_type == "s"
    assert first.active["B6"].value == "=1+1"
    assert list(first.active.values) == list(second.active.values)
